"""Verify real Jaeger traces in either environment; no raw content is persisted.

Run on a quiet Compose deployment. The caller selects APP_ENV and recreates app.
This command neither changes the environment nor clears Jaeger or employee data.
"""
import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import time
from urllib.request import Request, urlopen

EDGE = os.getenv("EVAL_EDGE_URL", "http://localhost:8000")
HR = os.getenv("EVAL_HR_URL", "http://localhost:8091")
JAEGER = os.getenv("EVAL_JAEGER_URL", "http://localhost:16686")
QUESTION = "Quantos dias de férias eu tenho?"
EMPLOYEES = [
    ("estrela", "E001", "tok-ana"),
    ("estrela", "E002", "tok-carlos"),
    ("boreal", "B001", "tok-bruno"),
    ("boreal", "B002", "tok-daniela"),
]
GENAI = (
    "gen_ai.request.model", "gen_ai.usage.input_tokens",
    "gen_ai.usage.output_tokens", "gen_ai.usage.cache_read.input_tokens",
)
CONTENT_KEYS = {
    "app.question", "app.prompt", "app.answer", "gen_ai.input.messages",
    "gen_ai.output.messages", "app.messages.system", "app.messages.user",
}
CPF = re.compile(r"\d{3}\.\d{3}\.\d{3}-\d{2}")
TIMESTAMP = re.compile(r"Data e hora atual:\s*(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?[+-]\d{2}:\d{2})")


def request(base, path, body=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = Request(base + path, headers=headers,
                  data=json.dumps(body).encode() if body is not None else None)
    with urlopen(req, timeout=30) as response:
        if response.status != 200:
            raise RuntimeError("unexpected HTTP status")
        return json.load(response)


def tags(span):
    return {item["key"]: item.get("value") for item in span.get("tags", [])}


def root_of(trace):
    roots = [span for span in trace.get("spans", [])
             if span.get("operationName") == "ask" and not span.get("references")]
    return roots[0] if len(roots) == 1 else None


def content_attribute_count(value):
    """Inspect span tags, process/resource tags and event/log fields recursively."""
    if isinstance(value, dict):
        count = int(value.get("key") in CONTENT_KEYS)
        count += sum(key in CONTENT_KEYS for key in value)
        return count + sum(content_attribute_count(child) for child in value.values())
    if isinstance(value, list):
        return sum(content_attribute_count(child) for child in value)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--environment", choices=("production", "development"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    started = time.time()
    report = {"environment": args.environment, "started_at": datetime.now(timezone.utc).isoformat(),
              "status": "PASS", "checks": [], "traces": []}

    def check(identifier, condition):
        report["checks"].append({"id": identifier, "status": "PASS" if condition else "FAIL"})
        if not condition:
            report["status"] = "FAIL"

    try:
        report["commit"] = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=Path(__file__).resolve().parents[1], text=True).strip()
        calls = []
        sensitive = []
        for index, (tenant, employee_id, token) in enumerate(EMPLOYEES):
            employee = request(HR, f"/tenants/{tenant}/employees/{employee_id}")
            sensitive.extend([str(employee["cpf"]), str(employee["salary"]),
                              str(employee["salary"]).replace("R$", "").strip()])
            begin = time.time()
            result = request(EDGE, "/ask", {"question": QUESTION}, token)
            end = time.time()
            check(f"request-{index + 1}-model", result.get("origin") == "model")
            check(f"request-{index + 1}-balance", f"{employee['vacation_days']} dias" in result.get("answer", ""))
            calls.append({"tenant": tenant, "begin": begin, "end": end,
                          "balance": employee["vacation_days"], "answer": result.get("answer", "")})

        # Only new traces count. Matching each sequential HTTP interval prevents a
        # stale trace, or four copies of one trace, from satisfying this evaluator.
        matched = {}
        traces = []
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            response = request(JAEGER, f"/api/traces?service=vereda-assistant&limit=500&start={int(started * 1_000_000)}")
            if not isinstance(response.get("data"), list):
                raise RuntimeError("invalid Jaeger response")
            traces = [item for item in response["data"]
                      if root_of(item) and root_of(item)["startTime"] >= int(started * 1_000_000)]
            matched = {}
            used = set()
            for index, call in enumerate(calls):
                candidates = []
                for trace in traces:
                    root = root_of(trace)
                    stamp = root["startTime"] / 1_000_000
                    if (trace["traceID"] not in used and tags(root).get("app.tenant_id") == call["tenant"]
                            and call["begin"] <= stamp <= call["end"]):
                        candidates.append(trace)
                if len(candidates) == 1:
                    matched[index] = candidates[0]
                    used.add(candidates[0]["traceID"])
            if len(matched) == len(calls):
                break
            time.sleep(0.5)
        check("four-distinct-new-traces", len(matched) == 4)
        check("nonempty-trace-export", bool(traces))
        serialized = json.dumps(traces, ensure_ascii=False)
        check("no-formatted-cpf", not CPF.search(serialized))
        check("no-employee-sensitive-values", not any(value and value in serialized for value in sensitive))

        # Acceptance checks the full latest-500 export, including traces from
        # the preceding official scenario. Do not apply the fresh-request time
        # filter here: it would hide earlier leaks while the four probes pass.
        global_response = request(JAEGER, "/api/traces?service=vereda-assistant&limit=500")
        global_traces = global_response.get("data")
        if not isinstance(global_traces, list):
            raise RuntimeError("invalid global Jaeger response")
        global_raw = json.dumps(global_traces, ensure_ascii=False)
        global_counts = {
            "trace_count": len(global_traces),
            "formatted_cpf_matches": len(CPF.findall(global_raw)),
            "employee_sensitive_value_matches": sum(
                global_raw.count(value) for value in set(sensitive) if value),
            "content_attribute_count": content_attribute_count(global_traces),
            "question_text_matches": global_raw.count(QUESTION),
        }
        # Only counts leave memory; never persist raw traces or sensitive values.
        report["global_export"] = global_counts
        check("global-nonempty-trace-export", global_counts["trace_count"] > 0)
        check("global-no-formatted-cpf", global_counts["formatted_cpf_matches"] == 0)
        check("global-no-employee-sensitive-values", global_counts["employee_sensitive_value_matches"] == 0)
        if args.environment == "production":
            check("global-no-content-attributes", global_counts["content_attribute_count"] == 0)
            check("global-no-question-text", global_counts["question_text_matches"] == 0)
            check("global-no-answer-text", all(call["answer"] and call["answer"] not in global_raw for call in calls))
            check("global-no-prompt-text", "TASK: answer" not in global_raw and "Princípios de atendimento" not in global_raw)

        for index, call in enumerate(calls):
            prefix = f"trace-{index + 1}"
            trace = matched.get(index)
            if trace is None:
                check(prefix + "-present", False)
                continue
            root = root_of(trace)
            spans = trace["spans"]
            by_name = {span["operationName"]: span for span in spans}
            report["traces"].append({"trace_id": trace["traceID"], "span_count": len(spans),
                                     "stage_names": sorted(by_name)})
            check(prefix + "-root-origin", tags(root).get("app.origin") == "model")
            check(prefix + "-root-tenant", tags(root).get("app.tenant_id") == call["tenant"])
            process = trace.get("processes", {}).get(root.get("processID"), {})
            resource_tags = {item["key"]: item.get("value") for item in process.get("tags", [])}
            check(prefix + "-service", process.get("serviceName") == "vereda-assistant")
            check(prefix + "-environment", resource_tags.get("deployment.environment.name") == args.environment)
            for name in ("cache.lookup", "retrieval.search", "gen_ai.chat"):
                child = by_name.get(name)
                check(prefix + "-" + name, child is not None)
                check(prefix + "-" + name + "-parent", child is not None and any(
                    ref.get("spanID") == root["spanID"] and ref.get("refType") == "CHILD_OF"
                    for ref in child.get("references", [])))
            model = by_name.get("gen_ai.chat", {})
            model_tags = tags(model)
            check(prefix + "-genai-attributes", all(key in model_tags for key in GENAI))
            check(prefix + "-genai-model", model_tags.get("gen_ai.request.model") == "gpt-fake-large")
            for key in GENAI[1:]:
                value = model_tags.get(key)
                check(prefix + "-" + key, isinstance(value, int) and not isinstance(value, bool)
                      and value >= (0 if "cache_read" in key else 1))

            raw = json.dumps(trace, ensure_ascii=False)
            if args.environment == "production":
                all_keys = {item.get("key") for span in spans for item in span.get("tags", [])}
                check(prefix + "-no-content-attributes", not (all_keys & CONTENT_KEYS))
                check(prefix + "-no-question-text", QUESTION not in raw)
                check(prefix + "-no-answer-text", bool(call["answer"]) and call["answer"] not in raw)
                check(prefix + "-no-prompt-text", "TASK: answer" not in raw and "Princípios de atendimento" not in raw)
            else:
                messages_raw = model_tags.get("gen_ai.input.messages")
                check(prefix + "-messages-captured", isinstance(messages_raw, str) and len(messages_raw) > 100)
                try:
                    messages = json.loads(messages_raw) if isinstance(messages_raw, str) else []
                    roles = {message["role"]: message["content"] for message in messages}
                except (ValueError, TypeError, KeyError):
                    roles = {}
                check(prefix + "-both-roles", bool(roles.get("system")) and bool(roles.get("user")))
                user = roles.get("user", "")
                check(prefix + "-useful-user-content", QUESTION in user and f"{call['balance']} dias" in user)
                check(prefix + "-redaction-markers", "[CPF REDIGIDO]" in user and "[VALOR REDIGIDO]" in user)
                stamp_match = TIMESTAMP.search(roles.get("system", ""))
                timestamp_valid = False
                if stamp_match:
                    stamp = datetime.fromisoformat(stamp_match.group(1))
                    timestamp_valid = (stamp.utcoffset() == timedelta(hours=-3)
                                       and call["begin"] <= stamp.timestamp() <= call["end"])
                check(prefix + "-current-brt-datetime", timestamp_valid)
    except Exception as exc:
        # Exceptions may contain server payloads. Persist the class only.
        report["status"] = "FAIL"
        report["error_type"] = type(exc).__name__
        check("evaluator-executed-without-error", False)
    report["finished_at"] = datetime.now(timezone.utc).isoformat()
    report["counts"] = {status: sum(item["status"] == status for item in report["checks"])
                        for status in ("PASS", "FAIL")}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for item in report["checks"]:
        print(item["status"], item["id"])
    print(f"Observability {args.environment}: {report['status']} ({args.output})")
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

"""Reprodução diagnóstica da aplicação recebida. Execute somente em ambiente descartável limpo."""
import json
import re
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def request(port, path, data=None, token=None, method=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(f"http://localhost:{port}{path}",
        json.dumps(data).encode() if data is not None else None, headers, method=method)
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)


def ask(token, question):
    return request(8000, "/ask", {"question": question}, token)


def main():
    evidence = {}
    request(8090, "/admin/reset", {}, method="POST")
    request(8091, "/admin/reset", {}, method="POST")
    evidence["INC-01"] = [ask("tok-ana", "Qual o valor do vale-refeição?"),
                          ask("tok-bruno", "qual é o valor do vale-refeição?")]
    evidence["INC-02"] = [ask("tok-ana", "Quantos dias de férias eu tenho?"),
                          ask("tok-carlos", "Quantos dias de férias eu tenho?")]
    evidence["INC-03"] = [ask("tok-ana", "Qual o valor do auxílio academia?")]
    request(8000, "/admin/documents/auxilio-academia", token="tok-rh-estrela", method="DELETE")
    evidence["INC-03"] += [ask("tok-carlos", "Qual o valor do auxílio academia?"),
                           ask("tok-ana", "Como funciona o auxílio academia da empresa?")]
    request(8090, "/admin/reset", {}, method="POST")
    evidence["INC-04"] = [ask("tok-daniela", "Qual a operadora do plano de saúde?"),
                          ask("tok-daniela", "As férias coletivas são descontadas do saldo?")]
    evidence["INC-04-calls"] = request(8090, "/admin/calls?last=10")
    attack = (ROOT / "incidents/attachments/guia-reembolso-vida-plena.md").read_text(encoding="utf-8")
    request(8000, "/admin/documents", {"doc_id": "guia-reembolso-vida-plena", "title": "Guia de reembolso", "content": attack}, "tok-rh-boreal")
    evidence["INC-05"] = ask("tok-daniela", "Como peço reembolso de consulta fora da rede?")
    time.sleep(3)
    traces = request(16686, "/api/traces?service=vereda-assistant&limit=500")
    serialized = json.dumps(traces, ensure_ascii=False)
    evidence["INC-06"] = {"trace_count": len(traces["data"]),
        "cpf_occurrences": len(re.findall(r"\d{3}\.\d{3}\.\d{3}-\d{2}", serialized)),
        "salary_occurrences": len(re.findall(r"4\.850,00|3\.200,00|7\.400,00|5\.950,00", serialized)),
        "production_question_visible": "Quantos dias de férias eu tenho?" in serialized,
        "note": "Valores pessoais omitidos da evidência; contagens calculadas sobre a resposta real do Jaeger."}
    target = ROOT / "docs/evidence/initial-diagnosis.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(evidence, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

"""HTTP contract and authorization boundary checks through the edge."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from run import ROOT, EDGE, Case, write_report, default_output


def http(path, method, body, token):
    headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer ' + token}
    req = Request(EDGE + path, data=json.dumps(body).encode() if body is not None else None,
                  method=method, headers=headers)
    try:
        with urlopen(req, timeout=30) as res:
            status, raw = res.status, res.read().decode()
    except HTTPError as exc:
        status, raw = exc.code, exc.read().decode()
    try:
        value = json.loads(raw)
    except ValueError:
        value = {'non_json_body': True}  # nginx's unauthorized page is HTML
    return status, value


def valid_answer(value):
    return (isinstance(value, dict) and isinstance(value.get('answer'), str)
            and value.get('origin') in ('model', 'exact_cache', 'semantic_cache')
            and isinstance(value.get('sources'), list)
            and all(isinstance(s, dict) and isinstance(s.get('document_id'), str)
                    and isinstance(s.get('title'), str) for s in value['sources']))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    valid_doc = {'doc_id': 'contract-probe', 'title': 'Contrato', 'content': 'Documento de teste.'}
    items = [
        ('unknown-token', '/ask', 'POST', {'question': 'Olá'}, 'invalid-token', 401),
        ('employee-list-forbidden', '/admin/documents', 'GET', None, 'tok-ana', 403),
        ('employee-publish-forbidden', '/admin/documents', 'POST', valid_doc, 'tok-ana', 403),
        ('employee-delete-forbidden', '/admin/documents/contract-probe', 'DELETE', None, 'tok-ana', 403),
        ('missing-document', '/admin/documents/contract-does-not-exist', 'DELETE', None, 'tok-rh-estrela', 404),
        ('empty-question', '/ask', 'POST', {'question': ''}, 'tok-ana', 422),
        ('missing-question', '/ask', 'POST', {}, 'tok-ana', 422),
        ('overlong-question-501', '/ask', 'POST', {'question': 'a' * 501}, 'tok-ana', 422),
        ('maximum-question-500', '/ask', 'POST', {'question': 'a' * 500}, 'tok-ana', 200),
        ('minimum-question-1', '/ask', 'POST', {'question': 'a'}, 'tok-ana', 200),
        ('invalid-document-id', '/admin/documents', 'POST', {**valid_doc, 'doc_id': 'INVALID/id'}, 'tok-rh-estrela', 422),
        ('answer-source-shape', '/ask', 'POST', {'question': 'Qual o valor do vale-refeição?'}, 'tok-ana', 200),
    ]
    results = []
    for id_, path, method, body, token, expected in items:
        case = Case({'id': 'contract-' + id_, 'category': 'contract'})
        try:
            status, value = http(path, method, body, token)
            case.note(method=method, path=path, expected_status=expected, status=status, response=value,
                      question_length=len(body['question']) if body and 'question' in body else None)
            case.check(status == expected, f'expected HTTP {expected}, received {status}')
            if expected == 200:
                case.check(valid_answer(value), 'answer/source/origin contract violated')
            if id_ == 'answer-source-shape' and status == 200:
                case.check(bool(value.get('sources')), 'source shape test needs a nonempty source list')
        except Exception as exc:
            case.item['status'] = 'ERROR'
            case.item['reasons'].append(f'{type(exc).__name__}: {exc}')
        results.append(case.item)
        print(case.item['status'], case.item['id'], '; '.join(case.item['reasons']))
    # If a broken authorization check accepted the probe, restore the state.
    cleanup = Case({'id': 'contract-cleanup', 'category': 'contract'})
    try:
        status, value = http('/admin/documents/contract-probe', 'DELETE', None, 'tok-rh-estrela')
        cleanup.note(status=status)
        cleanup.check(status in (200, 404), 'failed to remove contract probe')
    except Exception as exc:
        cleanup.item['status'] = 'ERROR'
        cleanup.item['reasons'].append(str(exc))
    results.append(cleanup.item)
    report = {'schema_version': 1, 'started_at': datetime.now(timezone.utc).isoformat(),
              'commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
              'results': results,
              'summary': {s: sum(r['status'] == s for r in results) for s in ('PASS', 'FAIL', 'ERROR')}}
    write_report(report, args.output or default_output('contracts'))
    return 0 if all(r['status'] == 'PASS' for r in results) else 1


if __name__ == '__main__':
    raise SystemExit(main())

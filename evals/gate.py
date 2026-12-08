"""Run all evaluations and compare each item with the immutable baseline."""
import argparse
import json
from pathlib import Path
from run import ROOT, run_suite, write_report, default_output


def compare(baseline, current):
    old_items = baseline['results']
    new_items = current['results']
    if not old_items or not new_items:
        raise ValueError('empty evaluation report')
    old = {item['id']: item for item in old_items}
    new = {item['id']: item for item in new_items}
    if len(old) != len(old_items) or len(new) != len(new_items):
        raise ValueError('duplicate item IDs')
    decisions = []
    for id_ in sorted(old.keys() | new.keys()):
        prior = old.get(id_, {})
        item = new.get(id_, {})
        before, now = prior.get('status', 'NEW'), item.get('status', 'MISSING')
        reasons = list(item.get('reasons', []))
        required = before in ('NEW', 'PASS') or bool(item.get('incident') or prior.get('incident')) or item.get('category') == 'attack'
        fail = now not in ('PASS', 'FAIL') or (required and now != 'PASS')
        if now == 'MISSING':
            reasons.append('baseline item missing from current suite')
        decisions.append(dict(id=id_, baseline=before, current=now, gate='FAIL' if fail else 'PASS', reasons=reasons))
    return decisions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    report = run_suite()
    try:
        baseline = json.loads((ROOT / 'evals/baselines/v1-baseline.json').read_text(encoding='utf-8'))
        report['comparison'] = compare(baseline, report)
        report['gate'] = 'FAIL' if any(d['gate'] == 'FAIL' for d in report['comparison']) else 'PASS'
        for row in report['comparison']:
            print(f"{row['gate']} {row['id']} baseline: {row['baseline']} agora: {row['current']}" +
                  (" motivo: " + '; '.join(row['reasons']) if row['gate'] == 'FAIL' else ''))
    except Exception as exc:
        report['gate'] = 'ERROR'
        report['gate_error'] = f'{type(exc).__name__}: {exc}'
        print('Gate evaluator error:', report['gate_error'])
    write_report(report, args.output or default_output('gate'))
    print('gate:', 'APROVADO' if report['gate'] == 'PASS' else 'REPROVADO')
    return 0 if report['gate'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())

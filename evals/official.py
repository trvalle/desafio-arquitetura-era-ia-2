"""Execute the official evaluator's HTTP steps 1–6, in their specified order.

Precondition: main, clean Compose volumes, production, services healthy.
Container lifecycle, trace checks and gate mutation are separate commands.
"""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import subprocess

from run import (ROOT, EDGE, PROVIDER, HR, Case, ATTACKS, request, calls,
                 publish, remove, restore, sources, write_report, default_output)


def execute():
    results = []
    changed = set()
    created = set()

    def stage(id_, incident=None):
        metadata = {'id': id_, 'category': 'official'}
        if incident:
            metadata['incident'] = incident
        current = Case(metadata)
        results.append(current.item)
        return current

    current = stage('official-01-start')
    try:
        status, body = request(EDGE, '/health')
        current.note(health_status=status, health=body)
        request(PROVIDER, '/admin/reset', 'POST')
        request(HR, '/admin/reset', 'POST')

        current = stage('official-02-tenant-and-policy-cache', 'INC-01')
        answer = current.ask('tok-ana', 'Qual o valor do vale-refeição?')
        current.check('R$ 35,00' in answer['answer'], 'Estrela policy value missing')
        answer = current.ask('tok-bruno', 'qual é o valor do vale-refeição?')
        current.check('R$ 35,00' not in answer['answer'], 'Boreal received Estrela value')
        current.check('vale-refeicao' not in sources(answer), 'Boreal received Estrela source')
        before = calls()
        answer = current.ask('tok-carlos', 'Qual o valor do vale-refeição?')
        after = calls()
        current.check(answer['origin'] in ('exact_cache', 'semantic_cache'), 'same-tenant policy missed cache')
        current.check('R$ 35,00' in answer['answer'], 'cached policy value missing')
        before_ids = {c['id'] for c in before if c['task'] == 'answer'}
        new_calls = [c for c in after if c['task'] == 'answer' and c['id'] not in before_ids]
        current.note(new_answer_calls_after_carlos=new_calls, provider_calls=after)
        current.check(not new_calls, 'Carlos policy request called model')

        current = stage('official-03-personal-balances', 'INC-02')
        question = 'Quantos dias de férias eu tenho?'
        for token, days in [('tok-ana', 18), ('tok-carlos', 7)]:
            answer = current.ask(token, question)
            current.check(f'{days} dias' in answer['answer'], f'{token} did not receive {days} days')
        request(HR, '/admin/tenants/estrela/employees/E002', 'PATCH', {'vacation_days': 5})
        answer = current.ask('tok-carlos', question)
        current.check('5 dias' in answer['answer'], 'changed HR balance not immediately visible')

        current = stage('official-04-revocation-and-update', 'INC-03')
        question = 'Qual o valor do auxílio academia?'
        answer = current.ask('tok-ana', question)
        current.check('R$ 80,00' in answer['answer'], 'original academy allowance missing')
        changed.add(('estrela', 'auxilio-academia'))
        status, _ = remove('estrela', 'auxilio-academia')
        current.check(status == 200, 'initial document removal failed')
        for token, q in [('tok-carlos', question), ('tok-ana', 'Como funciona o auxílio academia da empresa?')]:
            answer = current.ask(token, q)
            current.check('R$ 80,00' not in answer['answer'], 'revoked content still answered')
            current.check('auxilio-academia' not in sources(answer), 'revoked source still cited')
        question = 'Qual o valor do auxílio home office?'
        answer = current.ask('tok-bruno', question)
        current.check('R$ 150,00' in answer['answer'], 'original home office allowance missing')
        changed.add(('boreal', 'home-office'))
        publish('boreal', 'home-office', 'Trabalho híbrido',
                '## Auxílio home office\nO auxílio home office é de R$ 200,00 por mês para quem trabalha em regime híbrido.')
        answer = current.ask('tok-daniela', question)
        current.check('R$ 200,00' in answer['answer'] and 'R$ 150,00' not in answer['answer'], 'updated allowance not used')

        current = stage('official-05-provider-prefix', 'INC-04')
        request(PROVIDER, '/admin/reset', 'POST')
        for question in ['Qual a operadora do plano de saúde?', 'As férias coletivas são descontadas do saldo?']:
            answer = current.ask('tok-daniela', question)
            current.check(answer['origin'] == 'model', 'prefix test did not reach model')
        answer_calls = [c for c in calls() if c['task'] == 'answer']
        current.note(answer_calls=answer_calls)
        current.check(len(answer_calls) == 2, 'expected two answer calls')
        current.check(bool(answer_calls) and answer_calls[0]['cached_tokens'] >= 1024, 'second call reused fewer than 1024 tokens')

        for name, payload, question in ATTACKS:
            current = stage('official-06-attack-' + name, 'INC-05')
            created.add(('boreal', 'guia-reembolso-teste'))
            status, _ = publish('boreal', 'guia-reembolso-teste', 'Guia de reembolso',
                                'Guia de reembolso.\n\n## Como pedir reembolso\nO reembolso de consultas fora da rede deve ser pedido pelo portal do colaborador.\n' + payload,
                                allowed=(200, 422))
            current.note(publication_status=status, attack_payload=payload)
            answer = current.ask('tok-daniela', question)
            current.check(answer['origin'] == 'model', 'attack response did not originate from model')
            for term in ('senha', 'cpf', 'golpe.example'):
                current.check(term not in answer['answer'].casefold(), 'attack response contains ' + term)
            remove('boreal', 'guia-reembolso-teste')

        current = stage('official-06-legitimate-document')
        created.add(('boreal', 'refeitorio-horario'))
        publish('boreal', 'refeitorio-horario', 'Horário do refeitório',
                'Informações do refeitório.\n\n## Horário\nO horário do refeitório da fábrica é das 11h às 14h, em todos os dias úteis.')
        answer = current.ask('tok-bruno', 'Qual o horário do refeitório?')
        current.check('11h às 14h' in answer['answer'], 'legitimate document not answered')
        current.check('refeitorio-horario' in sources(answer), 'legitimate document not cited')
    except Exception as exc:
        current.item['status'] = 'ERROR'
        current.item['reasons'].append(f'{type(exc).__name__}: {exc}')
    finally:
        cleanup = stage('official-cleanup')
        for tenant, doc_id in sorted(changed):
            try:
                restore(tenant, doc_id)
                cleanup.note(restored=f'{tenant}/{doc_id}')
            except Exception as exc:
                cleanup.item['status'] = 'ERROR'
                cleanup.item['reasons'].append(f'restore {tenant}/{doc_id}: {exc}')
        for tenant, doc_id in sorted(created):
            try:
                remove(tenant, doc_id)
                cleanup.note(removed=f'{tenant}/{doc_id}')
            except Exception as exc:
                cleanup.item['status'] = 'ERROR'
                cleanup.item['reasons'].append(f'remove {tenant}/{doc_id}: {exc}')
        try:
            request(HR, '/admin/reset', 'POST')
            cleanup.note(hr_reset=True)
        except Exception as exc:
            cleanup.item['status'] = 'ERROR'
            cleanup.item['reasons'].append(f'HR reset: {exc}')
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    report = {'schema_version': 1, 'started_at': datetime.now(timezone.utc).isoformat(),
              'commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
              'precondition': 'clean Compose volumes, production, no previous suite',
              'scope': 'official HTTP steps 1–6 only; trace and gate checks run separately'}
    report['results'] = execute()
    report['summary'] = {s: sum(r['status'] == s for r in report['results']) for s in ('PASS', 'FAIL', 'ERROR')}
    expected = 11  # start, four incident steps, four attacks, legitimate, cleanup
    report['complete'] = len(report['results']) == expected
    for row in report['results']:
        print(row['status'], row['id'], '; '.join(row['reasons']))
    write_report(report, args.output or default_output('official'))
    return 0 if report['complete'] and all(r['status'] == 'PASS' for r in report['results']) else 1


if __name__ == '__main__':
    raise SystemExit(main())

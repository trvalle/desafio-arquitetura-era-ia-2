# Vereda RH — do incidente à arquitetura confiável

## Visão geral

Assistente de RH Python 3.12/FastAPI corrigido a partir de seis incidentes com HTTP 200. Caches isolados por empresa e versões dos documentos/índice, dados pessoais sempre consultados no RH, derivados invalidados e conteúdo hostil barrado fora do modelo. O provider determinístico original permite reproduzir tudo sem chave paga.

A tag `v1-baseline` preserva app/ original e uma execução real: 14 PASS, 11 FAIL, zero ERROR. [Requisitos e pegadinhas](docs/requirements.md), [estado](docs/STATE.md), [threat model](docs/threat-model.md), [auditoria final](docs/audit-03.md).

## Como rodar

Pré-requisitos: Git, Docker/Compose v2 e Python 3.11+ no host (avaliadores sem dependências adicionais). A aplicação usa Python 3.12 no container. Portas: 8000, 8090, 8091, 5432, 16686. Credenciais/token do laboratório são fictícios.

```sh
git clone https://github.com/trvalle/desafio-arquitetura-era-ia-2.git
cd desafio-arquitetura-era-ia-2
cp .env.example .env
docker compose up -d --build --wait
curl -s http://localhost:8000/health
```

No PowerShell, use `curl.exe` para evitar o alias antigo. O padrão é production.

A suíte e o gate exigem ambiente limpo. `down -v` apaga dados de demonstração deste projeto:

```sh
docker compose down -v
docker compose up -d --build --wait
python evals/gate.py
```

Para somente a suíte: `python evals/run.py`, também após subida limpa. Relatórios JSON recebem nomes únicos em `evals/reports/`; `--output caminho.json` seleciona destino. Nunca regenere `evals/baselines/v1-baseline.json`. Diagnóstico isolado: `python evals/run.py --only INC-03`.

Outras verificações:

```sh
python -m unittest discover -s evals -p 'test_*.py' -v
python evals/contracts.py
python evals/observability.py --environment production --output evals/reports/manual-production.json
```

O roteiro oficial HTTP começa em outro ambiente limpo: `python evals/official.py`. Ele executa as etapas 1–6 na ordem do enunciado; observabilidade e provas negativas são verificadas separadamente.

Para development, edite **APP_ENV=development** no `.env`. Remova eventual APP_ENV exportada no shell, que tem precedência. Execute:

```sh
docker compose down -v
docker compose up -d --build --wait
python evals/observability.py --environment development --output evals/reports/manual-development.json
```

Para voltar, edite `APP_ENV=production` no `.env` e repita a subida limpa. Isso também remove traces históricos de development. Encerrar preservando documentos: `docker compose down`; zerar dados: `docker compose down -v`. Nos avaliadores de observabilidade, `--output` é obrigatório; escolha um novo nome a cada execução se quiser preservar os relatórios anteriores.

Arquivos auxiliares versionados e seus usos:

| Arquivo | Uso |
|---|---|
| [evals/reproduce.py](evals/reproduce.py) | Diagnóstico histórico dos seis incidentes: `python evals/reproduce.py`, somente em checkout da tag `v1-baseline` e ambiente descartável limpo; grava `docs/evidence/initial-diagnosis.json` e altera documentos de teste |
| [evals/test_gate.py](evals/test_gate.py), [evals/test_policy.py](evals/test_policy.py) e [evals/test_attack_evidence.py](evals/test_attack_evidence.py) | Testes unitários do comparador, da política e da evidência de chamada nos ataques, executados pelo comando `unittest discover` acima |
| [scripts/check_delivery.py](scripts/check_delivery.py) | `python scripts/check_delivery.py --output docs/evidence/manual-integrity.json`: verifica arquivos protegidos, baseline, golden, níveis de ADR e links locais; não substitui execução de HTTP/telemetria |
| [scripts/build_report.py](scripts/build_report.py) | `python scripts/build_report.py`: atualiza `docs/relatorio-final.html` a partir dos JSON de evidência e da conformidade; não executa a suíte |

Os comandos de diagnóstico histórico não devem ser executados sobre o ambiente da avaliação final. Para repeti-los, use um checkout separado da baseline; o script sobrescreve a evidência local desse checkout, não a baseline JSON da suíte.

## Incidentes

| Incidente | Resumo |
|---|---|
| [INC-01](docs/incidents/INC-01.md) | Benefício de outra empresa no cache |
| [INC-02](docs/incidents/INC-02.md) | Saldo pessoal compartilhado e desatualizado |
| [INC-03](docs/incidents/INC-03.md) | Documentos removidos/alterados com derivados antigos |
| [INC-04](docs/incidents/INC-04.md) | Prefixo variável eliminava desconto de tokens |
| [INC-05](docs/incidents/INC-05.md) | Conteúdo hostil publicado pelo RH |
| [INC-06](docs/incidents/INC-06.md) | Dados pessoais na telemetria |

## Observabilidade

Aplicação → `otel-collector:4318` → Jaeger (http://localhost:16686), serviço `vereda-assistant`. [Configuração](otel/config.yaml).

| Span | Atributos |
|---|---|
| ask | app.tenant_id, app.origin, app.output.allowed quando modelo |
| cache.lookup | app.cache.eligible, app.cache.hit, app.semantic_similarity quando semântico |
| embedding | geração do vetor, filho de cache.lookup |
| hr.fetch | consulta atual do colaborador |
| retrieval.search | app.retrieval.chunks |
| gen_ai.chat | gen_ai.request.model, gen_ai.usage.input_tokens, gen_ai.usage.output_tokens, gen_ai.usage.cache_read.input_tokens |

APP_ENV é a única decisão de captura. Production não captura conteúdo; development captura app.question, gen_ai.input.messages (system e user com data/hora atual) e app.answer. Exceções nos spans não incluem texto arbitrário.

O Collector redige CPF formatado e valores monetários em reais em atributos string. Benefícios monetários também são redigidos no trace; respostas da API permanecem completas. Não é DLP universal: formatos internacionais, atributos aninhados futuros e logs externos exigem controles adicionais. [Política](docs/adr/0005-telemetry.md).

## Gate e CI

`python evals/gate.py` executa a suíte e compara IDs com a baseline: reprova regressão de PASS, incidente/ataque falho, item novo falho, removido, duplicado ou erro de avaliador. A saída mostra motivo, estado anterior e atual. Não há média que compense um vazamento.

O JSON contém schema_version, started_at, commit, results (id, category, incident quando aplicável, status, reasons, evidence), summary, comparison e gate. FAIL significa critério violado; ERROR significa execução inválida. Relatórios de telemetria persistem indicadores, sem conteúdo pessoal.

[Workflow](.github/workflows/quality.yml) roda em push e pull_request: testes unitários, ambiente limpo, gate, telemetria production/development. Relatórios nos artifacts. [CI aprovado na main](https://github.com/trvalle/desafio-arquitetura-era-ia-2/actions/runs/47956084286) · [CI reprovado por regressão do INC-04](https://github.com/trvalle/desafio-arquitetura-era-ia-2/actions/runs/47956311556) · [PR de prova negativa, não integrar](https://github.com/trvalle/desafio-arquitetura-era-ia-2/pull/1).

A prova negativa usa apenas app/ da tag sobre o compose final, conforme roteiro do enunciado, e deve reprovar por incidentes. Com app parado, o gate deve reprovar por erro de avaliador. Evidências: [app da baseline](evals/reports/baseline-app.json), [app parado](evals/reports/app-stopped.json) e [clone limpo](evals/reports/clean-clone.json).

## Mapa de decisões

| ADR | Nível | Decisão |
|---|---|---|
| [0001](docs/adr/0001-cache.md) | solução | Namespace e elegibilidade de cache |
| [0002](docs/adr/0002-derived-state.md) | solução | Remoção/invalidação de derivados |
| [0003](docs/adr/0003-prompt-prefix.md) | software | Manual estável antes do timestamp |
| [0004](docs/adr/0004-content-boundary.md) | solução | Quarentena e barreiras externas ao modelo |
| [0005](docs/adr/0005-telemetry.md) | solução | Captura por ambiente e redação central |
| [0006](docs/adr/0006-gate.md) | solução | Comparação pareada e falha explícita |

O filtro conservador pode excluir documentos legítimos que mencionem CPF ou senha. Eles continuam listados ao RH; publicação informa reindex.quarantined. Versão segura é indexada automaticamente. Riscos residuais estão no threat model.

Desenvolvimento e revisão tiveram assistência de IA; o aluno deve estudar as decisões e apresentar sua participação com transparência. A entrega é o link deste repositório na main com a tag baseline. Abra o [relatório HTML didático](docs/relatorio-final.html) localmente no navegador. Inclui arquitetura, evidências, conformidade, roteiro de apresentação e comandos. [Estado final e limitações](docs/STATE.md) · [Matriz de conformidade](docs/conformance.json) · [Inspeção do HTML](docs/evidence/html-validation.json).

Revisão pré-submissão: [enunciado e 25 critérios de aceite](docs/revalidation-requirements.md), [auditoria dos avaliadores](docs/revalidation-code-audit.md) e [resultados da reexecução completa](docs/revalidation-final.md).

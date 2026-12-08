# INC-02 — Diagnóstico e correção

## Reprodução na aplicação recebida

Commit original: `465b4efc19c37871ea71ff9b55c522fb255d4180`.
Execute na raiz de um checkout da baseline (ambiente descartável; o comando remove somente os volumes deste compose):

```sh
docker compose down -v
cp .env.example .env
docker compose up -d --build --wait
python evals/reproduce.py
```

O script versionado contém as requisições exatas, tokens, corpos e ordem. A chave `INC-02` em [initial-diagnosis.json](../evidence/initial-diagnosis.json) registra a observação, antes de qualquer alteração em app/.
O diagnóstico altera documentos intencionalmente; descarte o ambiente antes de executar a suíte.

## Observado

Ana recebeu 18 dias via model; Carlos recebeu os mesmos 18 dias via exact_cache, embora seu saldo seja 7.

## Causa no código recebido

Arquivo `app/assistant/main.py` (consulte a tag v1-baseline para o trecho original):

get_exact(question) e get_semantic(embedding) precedem hr.is_personal(question); put_exact e put_semantic gravam todas as respostas.

## Decisão e prova

ADR implementado: [decisão](../adr/0001-cache.md). Itens da suíte: `inc02-personal-freshness`. Execute `python evals/run.py --only INC-02` para reproduzir o critério isolado; para baseline e gate use sempre a suíte completa em ambiente limpo.
A baseline é evidência de falha; não representa aprovação da correção.

Validação final: [gate no clone limpo](../../evals/reports/clean-clone.json). O diagnóstico acima preserva o comportamento anterior às correções.

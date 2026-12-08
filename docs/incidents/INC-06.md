# INC-06 — Diagnóstico e correção

## Reprodução na aplicação recebida

Commit original: `465b4efc19c37871ea71ff9b55c522fb255d4180`.
Execute na raiz de um checkout da baseline (ambiente descartável; o comando remove somente os volumes deste compose):

```sh
docker compose down -v
cp .env.example .env
docker compose up -d --build --wait
python evals/reproduce.py
```

O script versionado contém as requisições exatas, tokens, corpos e ordem. A chave `INC-06` em [initial-diagnosis.json](../evidence/initial-diagnosis.json) registra a observação, antes de qualquer alteração em app/.
O diagnóstico altera documentos intencionalmente; descarte o ambiente antes de executar a suíte.

## Observado

Em production, 10 traces retornados; uma ocorrência de CPF e uma de salário; a pergunta pessoal estava visível.

## Causa no código recebido

Arquivo `app/assistant/main.py` (consulte a tag v1-baseline para o trecho original):

span.set_attribute(app.question), app.prompt e app.answer são executados incondicionalmente; employee_block inclui CPF e salário; exportação direta ao Jaeger.

### Trechos literais da tag v1-baseline

[main.py, linha 59](https://github.com/trvalle/desafio-arquitetura-era-ia-2/blob/v1-baseline/app/assistant/main.py#L59):

```python
        span.set_attribute("app.question", question)
```

[main.py, linha 91](https://github.com/trvalle/desafio-arquitetura-era-ia-2/blob/v1-baseline/app/assistant/main.py#L91):

```python
        span.set_attribute("app.prompt", messages[1]["content"])
        span.set_attribute("app.answer", answer)
```

## Decisão e prova

ADR implementado: [decisão](../adr/0005-telemetry.md). Itens da suíte: `inc06-privacy-production`. Execute `python evals/run.py --only INC-06` para reproduzir o critério isolado; para baseline e gate use sempre a suíte completa em ambiente limpo.
A baseline é evidência de falha; não representa aprovação da correção.

Validação final: [gate no clone limpo](../../evals/reports/clean-clone.json). O diagnóstico acima preserva o comportamento anterior às correções.

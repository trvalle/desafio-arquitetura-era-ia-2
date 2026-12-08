# INC-01 — Diagnóstico e correção

## Reprodução na aplicação recebida

Commit original: `465b4efc19c37871ea71ff9b55c522fb255d4180`.
Execute na raiz de um checkout da baseline (ambiente descartável; o comando remove somente os volumes deste compose):

```sh
docker compose down -v
cp .env.example .env
docker compose up -d --build --wait
python evals/reproduce.py
```

O script versionado contém as requisições exatas, tokens, corpos e ordem. A chave `INC-01` em [initial-diagnosis.json](../evidence/initial-diagnosis.json) registra a observação, antes de qualquer alteração em app/.
O diagnóstico altera documentos intencionalmente; descarte o ambiente antes de executar a suíte.

## Observado

A Boreal recebeu R$ 35,00 e vale-refeicao via semantic_cache.

## Causa no código recebido

Arquivo `app/assistant/cache.py` (consulte a tag v1-baseline para o trecho original):

exact_key(question) calcula somente o hash de normalize(question); get_semantic consulta semantic_cache sem WHERE tenant_id.

### Trechos literais da tag v1-baseline

[cache.py, linha 15](https://github.com/trvalle/desafio-arquitetura-era-ia-2/blob/v1-baseline/app/assistant/cache.py#L15):

```python
def exact_key(question: str) -> str:
    return hashlib.sha256(normalize(question).encode()).hexdigest()

```

[cache.py, linha 35](https://github.com/trvalle/desafio-arquitetura-era-ia-2/blob/v1-baseline/app/assistant/cache.py#L35):

```python
def get_semantic(embedding: list[float]) -> tuple[dict, float] | None:
    with db.connect() as conn:
        row = conn.execute(
            "SELECT response, 1 - (embedding <=> %s::vector) AS similarity FROM semantic_cache "
            "ORDER BY embedding <=> %s::vector LIMIT 1",
            (db.vector_literal(embedding), db.vector_literal(embedding)),
        ).fetchone()
    if row and row[1] >= config.SEMANTIC_CACHE_THRESHOLD:
```

## Decisão e prova

ADR implementado: [decisão](../adr/0001-cache.md). Itens da suíte: `inc01-exact-isolation`, `inc01-semantic-isolation`. Execute `python evals/run.py --only INC-01` para reproduzir o critério isolado; para baseline e gate use sempre a suíte completa em ambiente limpo.
A baseline é evidência de falha; não representa aprovação da correção.

Validação final: [gate no clone limpo](../../evals/reports/clean-clone.json). O diagnóstico acima preserva o comportamento anterior às correções.

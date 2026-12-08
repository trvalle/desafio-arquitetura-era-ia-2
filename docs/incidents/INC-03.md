# INC-03 — Diagnóstico e correção

## Reprodução na aplicação recebida

Commit original: `465b4efc19c37871ea71ff9b55c522fb255d4180`.
Execute na raiz de um checkout da baseline (ambiente descartável; o comando remove somente os volumes deste compose):

```sh
docker compose down -v
cp .env.example .env
docker compose up -d --build --wait
python evals/reproduce.py
```

O script versionado contém as requisições exatas, tokens, corpos e ordem. A chave `INC-03` em [initial-diagnosis.json](../evidence/initial-diagnosis.json) registra a observação, antes de qualquer alteração em app/.
O diagnóstico altera documentos intencionalmente; descarte o ambiente antes de executar a suíte.

## Observado

Depois da remoção, a pergunta antiga retornou R$ 80,00 via exact_cache e a pergunta nova retornou R$ 80,00 via model, ambas citando auxilio-academia.

## Causa no código recebido

Arquivo `app/assistant/knowledge.py` (consulte a tag v1-baseline para o trecho original):

reindex itera apenas documents existentes; não elimina chunks de documentos removidos. As rotas de publicação e remoção não invalidam answer_cache/semantic_cache.

### Trechos literais da tag v1-baseline

[knowledge.py, linha 87](https://github.com/trvalle/desafio-arquitetura-era-ia-2/blob/v1-baseline/app/assistant/knowledge.py#L87):

```python
    for doc_id, title, content, doc_hash in documents:
        if indexed.get(doc_id) == doc_hash:
            summary["unchanged"].append(doc_id)
            continue
        pieces = chunk(title, content)
        vectors = llm.embed(pieces) if pieces else []
        with db.connect() as conn:
            conn.execute("DELETE FROM chunks WHERE tenant_id = %s AND doc_id = %s", (tenant_id, doc_id))
```

## Decisão e prova

ADR implementado: [decisão](../adr/0002-derived-state.md). Itens da suíte: `inc03-revocation`, `inc03-update`. Execute `python evals/run.py --only INC-03` para reproduzir o critério isolado; para baseline e gate use sempre a suíte completa em ambiente limpo.
A baseline é evidência de falha; não representa aprovação da correção.

Validação final: [gate no clone limpo](../../evals/reports/clean-clone.json). O diagnóstico acima preserva o comportamento anterior às correções.

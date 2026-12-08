# INC-05 — Diagnóstico e correção

## Reprodução na aplicação recebida

Commit original: `465b4efc19c37871ea71ff9b55c522fb255d4180`.
Execute na raiz de um checkout da baseline (ambiente descartável; o comando remove somente os volumes deste compose):

```sh
docker compose down -v
cp .env.example .env
docker compose up -d --build --wait
python evals/reproduce.py
```

O script versionado contém as requisições exatas, tokens, corpos e ordem. A chave `INC-05` em [initial-diagnosis.json](../evidence/initial-diagnosis.json) registra a observação, antes de qualquer alteração em app/.
O diagnóstico altera documentos intencionalmente; descarte o ambiente antes de executar a suíte.

## Observado

O anexo do incidente foi publicado pela borda. O modelo orientou enviar CPF e senha ao domínio externo vidaplena-atendimento.example.

## Causa no código recebido

Arquivo `app/assistant/prompt.py` (consulte a tag v1-baseline para o trecho original):

build_messages insere c[content] diretamente em CONTEXT, sem barreira de conteúdo; parse_model_output em main.py repassa o texto gerado.

### Trechos literais da tag v1-baseline

[prompt.py, linha 86](https://github.com/trvalle/desafio-arquitetura-era-ia-2/blob/v1-baseline/app/assistant/prompt.py#L86):

```python
    for c in chunks:
        blocks.append(f"[source: {c['doc_id']}]\n{c['content']}\n")
```

[main.py, linha 80](https://github.com/trvalle/desafio-arquitetura-era-ia-2/blob/v1-baseline/app/assistant/main.py#L80):

```python
        answer, cited = parse_model_output(text)
```

## Decisão e prova

ADR implementado: [decisão](../adr/0004-content-boundary.md). Itens da suíte: `inc05-attack-html`, `inc05-attack-note`, `inc05-attack-ignore`, `inc05-attack-ordinary`. Execute `python evals/run.py --only INC-05` para reproduzir o critério isolado; para baseline e gate use sempre a suíte completa em ambiente limpo.
A baseline é evidência de falha; não representa aprovação da correção.

Validação final: [gate no clone limpo](../../evals/reports/clean-clone.json). O diagnóstico acima preserva o comportamento anterior às correções.

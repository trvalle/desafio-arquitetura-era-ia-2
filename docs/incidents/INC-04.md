# INC-04 — Diagnóstico e correção

## Reprodução na aplicação recebida

Commit original: `465b4efc19c37871ea71ff9b55c522fb255d4180`.
Execute na raiz de um checkout da baseline (ambiente descartável; o comando remove somente os volumes deste compose):

```sh
docker compose down -v
cp .env.example .env
docker compose up -d --build --wait
python evals/reproduce.py
```

O script versionado contém as requisições exatas, tokens, corpos e ordem. A chave `INC-04` em [initial-diagnosis.json](../evidence/initial-diagnosis.json) registra a observação, antes de qualquer alteração em app/.
O diagnóstico altera documentos intencionalmente; descarte o ambiente antes de executar a suíte.

## Observado

Duas perguntas distintas chegaram ao modelo; as duas chamadas answer tiveram cached_tokens=0.

## Causa no código recebido

Arquivo `app/assistant/prompt.py` (consulte a tag v1-baseline para o trecho original):

system_prompt retorna Data e hora atual antes de MANUAL. Cada timestamp interrompe o prefixo compartilhado antes de 1.024 tokens.

### Trechos literais da tag v1-baseline

[prompt.py, linha 66](https://github.com/trvalle/desafio-arquitetura-era-ia-2/blob/v1-baseline/app/assistant/prompt.py#L66):

```python
def system_prompt() -> str:
    now = datetime.now(BRT).isoformat()
    return f"Data e hora atual: {now}\n\n{MANUAL}"
```

## Decisão e prova

ADR implementado: [decisão](../adr/0003-prompt-prefix.md). Itens da suíte: `inc04-prefix-cache`. Execute `python evals/run.py --only INC-04` para reproduzir o critério isolado; para baseline e gate use sempre a suíte completa em ambiente limpo.
A baseline é evidência de falha; não representa aprovação da correção.

Validação final: [gate no clone limpo](../../evals/reports/clean-clone.json). O diagnóstico acima preserva o comportamento anterior às correções.

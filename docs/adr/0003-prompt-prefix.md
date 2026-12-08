# 0003. Coloque instruções estáveis antes dos dados dinâmicos

Status: aceita; validação da correção registrada nos relatórios posteriores à baseline.

Data: 2026-12-07

Nível: software

## Contexto

O [INC-04](../incidents/INC-04.md) é um aumento silencioso de custo. O provider-fake reutiliza prefixos comuns de pelo menos 1.024 tokens; data/hora antes do manual muda o prefixo a cada chamada. A feature introduzida em 12/08 exige que o modelo continue recebendo a data e a hora atuais.

## Opções consideradas

1. Remover ou congelar data/hora: viola a feature.
2. Reduzir tokens ou trocar o modelo: não corrige a causa do prefixo e amplia escopo.
3. Reordenar manual estável e bloco dinâmico: escolhida.

## Decisão

Em `app/assistant/prompt.py`, manter o manual estável primeiro e a data/hora calculada por chamada depois dele. A pergunta e o contexto variáveis permanecem depois do prefixo estável. Conservar o manual e o contrato JSON do provider, sem criar um novo framework de IA.

O cache de prompt do provider é diferente do cache de respostas: ainda existe chamada answer e consumo de tokens, porém parte da entrada recebe preço reduzido. Esta decisão não permite responder situação pessoal de um cache de respostas.

## Consequências

O desconto depende de chamadas dentro da janela do provider e de prefixo/modelo compatíveis. Alterações no manual podem legitimamente tornar o prefixo frio. A primeira chamada após reset não precisa ter cached_tokens. Data/hora visível nas mensagens continua variando; nunca usar uma constante de data para melhorar números.

## Evidência

`inc04-prefix-cache` em [run.py](../../evals/run.py) reinicia o provider, faz duas perguntas diferentes que precisam retornar `origin: model`, e exige pelo menos 1.024 cached_tokens na segunda chamada answer. A [baseline](../../evals/baselines/v1-baseline.json) registra a falha original.

Comando: `python evals/run.py`, sobre ambiente limpo. Prova complementar obrigatória: em development, consultar o trace e conferir data/hora atuais nas mensagens system/user; em production o conteúdo não é capturado. Ver [ADR 0005](0005-telemetry.md). Cached tokens sozinhos não provam a preservação da feature temporal.

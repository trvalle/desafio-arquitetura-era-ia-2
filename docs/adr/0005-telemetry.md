# 0005. Separe captura de conteúdo e redação na exportação

Status: aceita; validação da correção registrada nos relatórios posteriores à baseline.

Data: 2026-12-07

Nível: solução

## Contexto

O [INC-06](../incidents/INC-06.md) expõe CPF e salário nos traces. Suporte precisa inspecionar mensagens em development; production não deve capturar conteúdo. Redigir somente em pontos da aplicação não protege de um atributo sensível introduzido amanhã.

## Opções consideradas

1. Desligar telemetria: perde diagnóstico exigido.
2. Redigir só na app: não estabelece barreira antes do backend.
3. Controlar captura na aplicação e redigir no Collector: escolhida.

## Decisão

A aplicação usa um helper único de captura condicionado por `APP_ENV`: em production não registra pergunta, mensagens nem resposta; em development registra mensagens system/user para investigação. O Compose permite mudar a variável sem um `production` fixo sobrepor o `.env`.

Exportar OTLP somente para `otel-collector`, que exporta para o Jaeger. Usar Collector contrib 0.123.0 com configuração versionada em `otel/`. Processar atributos string para substituir o padrão de CPF e valores monetários em formato brasileiro com `R$` antes da exportação. Redigir todos os valores BRL é uma escolha conservadora que abrange os salários do hr-fake sem manter uma lista fixa dos quatro valores de teste.

Preservar o nome de serviço `vereda-assistant`; spans de consulta a cache, retrieval e chamada ao modelo; raiz com empresa e origem; chamada com `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` e `gen_ai.usage.cache_read.input_tokens`. Os números de tokens são metadados, não conteúdo pessoal.

## Consequências e limites

Development oferece visibilidade menor dos valores monetários, inclusive benefícios públicos, por segurança. Production perde texto detalhado intencionalmente, mantendo atribuição e tokens. Falhas de regex/OTTL ou mudança de formato precisam de novos testes; esta configuração não é detector universal de dados pessoais, não protege automaticamente logs externos, campos numéricos, imagens ou payloads fora dos atributos tratados. Acesso ao banco, provider e Jaeger deve ser restrito em implantação real; as portas locais são instrumentos do exercício.

## Evidência

`inc06-privacy-production` em [run.py](../../evals/run.py) exige um trace fresco antes de procurar CPF, salários e atributos de conteúdo. Isso impede aprovação por telemetria ausente. A [baseline](../../evals/baselines/v1-baseline.json) registra o vazamento original.

Provas adicionais obrigatórias: repetir perguntas pessoais em development; confirmar mensagens presentes, data/hora atuais, spans e atributos GenAI; procurar CPF e salários na API Jaeger; retornar a production e confirmar ausência de conteúdo. `python evals/run.py` é a suíte de production, não deve ser usado para alegar cobertura de development. O avaliador [observability.py](../../evals/observability.py) faz as provas complementares, correspondendo quatro requisições a quatro traces frescos distintos:

```sh
python evals/observability.py --environment production --output evals/reports/observability-production.json
python evals/observability.py --environment development --output evals/reports/observability-development.json
```

Cada comando pressupõe que a aplicação já foi recriada no ambiente indicado, conforme README; o script não muda `APP_ENV`. Conferir `docker compose config`, `otel/` e traces reais: a configuração sozinha não prova redação.

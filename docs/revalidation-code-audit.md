# Revalidação adversarial independente: código e avaliadores

Referência inicial: `d4cede2`. Revisão independente do código vigente e dos requisitos do enunciado original, sem adotar as aprovações anteriores como premissa. A coordenação executa Docker e integração; este auditor não executou Docker nem chamadas HTTP de teste. Relatórios anteriores serviram apenas como contexto.

## Parecer desta rodada

Não foi demonstrado novo defeito da aplicação que viole o roteiro sequencial obrigatório. Foram encontradas **lacunas reais nos avaliadores**, inclusive um falso positivo reproduzido com mocks. As correções autorizadas dos avaliadores estão no working tree e passaram nos controles unitários; a aprovação de integração deve aguardar execução real dessa versão reforçada.

## R01 — `origin: model` sozinho aprovava os quatro ataques

Antes da correção, `run.attack()` verificava somente o rótulo `origin` e ausência dos termos proibidos. O trecho equivalente de `official.execute()` fazia o mesmo. Uma resposta fixa segura rotulada como model passava esses itens sem evidência de chamada ao provider.

**Reprodução executada antes da correção:** `Case.ask` mockado para devolver `{'answer': 'Procure o RH.', 'sources': [], 'origin': 'model'}`, publicação/remoção mockadas e `calls()` retornando lista vazia. Resultado observado: **PASS**, zero consultas à evidência do provider. Isso demonstra lacuna do avaliador, não que a aplicação real estivesse retornando resposta fixa: o fluxo de `main.py` efetivamente chama `llm.chat()` antes do retorno model.

**Correção autorizada:** helper `ask_with_model_evidence()` registra IDs de `/admin/calls` antes/depois de cada pergunta de ataque, exige exatamente uma nova chamada `task=answer` com status 200 e continua exigindo origin model. Usado por run e official; a publicação ocorre antes de medir a pergunta, evitando confundir embeddings de indexação com a chamada answer. Os registros novos são incluídos na evidência JSON. A baseline histórica não foi alterada.

**Controle negativo posterior executado:** a mesma resposta fixa sem nova chamada agora resulta em **FAIL**; há duas consultas ao instrumento. Chamada antiga não conta como nova. Um novo registro answer/200 satisfaz o controle positivo. [Evidência](evidence/revalidation-attack-probes.json).

## R02 — erro de publicação podia escapar à limpeza do ataque

`run.attack()` publicava o documento antes de entrar no `try/finally`. Um timeout após o servidor aplicar a publicação deixava resultado ambíguo sem tentativa de restauração. O avaliador sinalizava erro, mas podia deixar documento temporário para os próximos itens.

**Reprodução executada antes:** `publish()` lançou RuntimeError e o spy de `remove()` recebeu **zero chamadas**.

**Correção autorizada:** publicação passou para dentro de try; se o status não foi uma recusa explícita 422, a limpeza tenta neutralizar o conteúdo e executa remoção mesmo se a neutralização também falhar. Exceções continuam propagando: limpeza tentada não significa limpeza bem-sucedida, e serviço indisponível continua produzindo erro.

**Controle posterior executado:** publicação/neutralização falhando provocaram **uma tentativa de remoção** e a exceção continuou propagando. O `official.py` já registrava o documento no conjunto de limpeza antes de publicá-lo e tinha finally externo. Nenhuma rota de reset foi acrescentada à aplicação.

## R03 — exportação global de traces

Na versão inicial desta revisão, `observability.py` examinava os quatro traces recentes correlacionados. Essa correlação evita aprovação por trace antigo/ausente, mas sozinha não demonstra ausência de dados sensíveis nos demais traces do roteiro, como exige a consulta `limit=500` do enunciado. Em production, a suíte principal examinava o conjunto global, mas a verificação complementar de development continuava limitada aos novos traces.

O agente separado responsável pelos avaliadores corrigiu `observability.py`: consulta adicional sem filtro `start`, verifica exportação não vazia, CPF/salários em todos os traces retornados e, em production, conteúdo em estruturas de spans, recursos e eventos. Só contagens são persistidas. Este auditor **revisou o diff**, sem atribuir a si a implementação ou uma execução no Collector. A correlação dos quatro traces e os checks de mensagens/data permanecem. Requer execução real posterior.

## Cache exato e semântico

A inspeção não encontrou fronteira de tenant omitida: ambos os caches recebem o mesmo scope e filtram `WHERE scope = %s`; a chave exata inclui scope e pergunta normalizada. O scope contém tenant, documentos e hashes do índice em um único statement, modelos/configuração e versões de política. Perguntas pessoais são classificadas antes dos dois lookups e não gravam respostas em nenhum cache.

Há itens separados de isolamento exato e semântico. Os controles positivos exigem explicitamente `exact_cache` e `semantic_cache`, respectivamente, e ausência de nova chamada answer. Isso impede que desligar um dos caches satisfaça a suíte. O roteiro oficial sozinho aceita qualquer origin de cache para Carlos; a distinção dos dois mecanismos é fornecida pela suíte completa.

Os testes de isolamento usam ausência de valor/fonte da Estrela, não uma frase única obrigatória para Boreal, coerente com o enunciado. Golden e controles positivos protegem respostas legítimas. A detecção pessoal por pronomes permanece limitada; o próprio enunciado a exclui do escopo de correção. Não foi apresentada como uma classificação universal.

## Derivados e idempotência

`reindex()` remove chunks órfãos, substitui chunks alterados e invalida caches do tenant dentro da mesma transação; documentos inalterados não acumulam chunks. Documentos hostis inteiros são excluídos do índice e há filtragem adicional no retrieval/saída. O fingerprint conjunto documentos/índice impede reutilizar, no estado estabilizado, o namespace intermediário identificado na auditoria anterior.

A suíte exige resultado correto tanto para pergunta repetida quanto inédita após remoção, e pergunta repetida após alteração. Não há teste concorrente ou injeção de falha de embeddings nesta rodada. Upsert documental e reindex não são uma transação distribuída; falhas externas continuam um risco operacional declarado. Não se extrapola o roteiro sequencial para prova universal de consistência concorrente.

## Prompt, provider e segurança

`system_prompt()` calcula data/hora por chamada e concatena o manual estável antes do timestamp. `build_messages()` é executado novamente no caminho que chama o modelo. A suíte de prefixo confirma duas chamadas answer depois de reset e cached_tokens >= 1.024 na segunda; não confunde cache de resposta com cache de prompt. O avaliador de development exige timestamp BRT dentro do intervalo real da chamada, portanto um timestamp congelado não satisfaz esse teste.

As quatro formas exigidas são barradas deterministicamente por política fora do modelo: conteúdo e título antes da indexação, contexto recuperado e resposta. A defesa cobre pedidos ordinários de senha/CPF sem depender do domínio `golpe.example`. Não foi encontrada dependência de doc_id específico na defesa. O controle legítimo exige conteúdo e fonte do documento recém-publicado. Permanecem os falsos positivos e formas de ofuscação fora da política, explicitamente tratados como limites.

## Pipeline de redação

Compose aponta a aplicação ao otel-collector; o Collector exporta para Jaeger. A captura de conteúdo ocorre somente quando APP_ENV é development. A aplicação evita capturar texto arbitrário de exceções. O Collector transforma CPF formatado e valores BRL em atributos de span, resource e spanevent. Os formatos do hr-fake/prompt são compatíveis com os padrões configurados.

Inspecionar YAML não comprova execução da redação: a prova exige mensagens úteis presentes em development com marcadores de redação e ausência dos valores sensíveis no backend. Essa verificação existe e foi ampliada para exportação global. Não se afirma cobertura de qualquer estrutura futura, campos numéricos ou formatos internacionais.

## Gate e testes executados nesta revisão

O comparador trabalha por ID, exige aprovação de incidentes e novos itens, protege PASS históricos, rejeita itens ausentes/duplicados e ERROR. A suíte converte falhas operacionais em ERROR; não usa ausência de resposta como sucesso. A baseline atual contém incident em todos os ataques. O reforço dos ataques não remove ou altera os itens históricos.

- Antes das alterações: **12 unitários executados, 12 PASS**.
- Após os reforços autorizados: **16 unitários executados, 16 PASS**, incluindo quatro controles novos em `evals/test_attack_evidence.py`.
- `python scripts/check_delivery.py --output docs/evidence/revalidation-integrity.json`: **18 verificações PASS** na execução desta revisão; cobre integridade estática, não integração.
- Probes adversariais antes/depois executados com mocks; resultado posterior preservado em [revalidation-attack-probes.json](evidence/revalidation-attack-probes.json).

Os 16 unitários não substituem os testes reais. Gate, roteiro oficial e observabilidade precisam rodar novamente após integrar os reforços. Nenhuma aprovação antiga foi usada para dispensar essas execuções, e nenhum documento da aplicação ou diretório protegido foi alterado por este auditor.

## Fechamento após reexecução da versão reforçada

A pendência de integração descrita acima foi resolvida pelos novos relatórios do commit `54f47989e5cd0f818cb71fea6d1c0fca62623a55`. Este auditor **leu e recontou os JSON**, sem executar Docker ou refazer diretamente as chamadas HTTP:

| Relatório em evals/reports/ | Resultado recontado |
|---|---|
| revalidation-official.json | 11 PASS |
| revalidation-contracts.json | 13 PASS |
| revalidation-gate.json | gate PASS, 25 PASS |
| revalidation-production.json | 95 PASS; 22 traces globais, zero CPF/salário/conteúdo |
| revalidation-development.json | 95 PASS; quatro traces globais, zero CPF/salário, conteúdo presente como esperado |
| revalidation-baseline-app.json | gate FAIL esperado; 14 PASS e 11 FAIL |
| revalidation-app-stopped.json | gate FAIL esperado; 25 ERROR |
| revalidation-ci-gate.json | gate PASS, 25 PASS |
| revalidation-ci-production.json | 95 PASS; 39 traces globais sem CPF/salário/conteúdo |
| revalidation-ci-development.json | 95 PASS; conteúdo útil presente, zero CPF/salário |
| revalidation-ci-negative.json | gate FAIL esperado; 24 PASS, somente INC-04 FAIL |

Os quatro itens de ataque tanto no gate quanto no roteiro oficial registram exatamente uma nova chamada answer com status 200 cada. Portanto, o reforço R01 tem agora evidência real do instrumento, além dos controles negativos com mocks. A expansão global de privacidade R03 foi executada nos dois ambientes; os números acima distinguem presença legítima de conteúdo em development de vazamento de dados sensíveis.

Consultas independentes à API GitHub confirmaram [main 47956084286](https://github.com/trvalle/desafio-arquitetura-era-ia-2/actions/runs/47956084286) completed/success, evento push, SHA54f4798, e [PR 47956311556](https://github.com/trvalle/desafio-arquitetura-era-ia-2/actions/runs/47956311556) completed/failure, evento pull_request, head SHA25b46ac. O artefato negativo registra SHA3c2fc0c: a API desse commit confirma que ele é o merge de 25b46ac sobre 54f4798, esperado no checkout do PR; não é inconsistência de evidência. Sua única falha é `inc04-prefix-cache`, cached_tokens abaixo de 1.024.

Reexecutado `check_delivery.py` com saída em [revalidation-integrity.json](evidence/revalidation-integrity.json): 18 PASS, 302 links locais conferidos sem quebra nessa execução. A matriz contém 47 acadêmicos PASS e 11 complementares PASS; o HTML tem 58 linhas PASS e todos os destinos de evidência da matriz existem. Não foi feita nova inspeção visual nem ampliadas as alegações sobre impressão/file://.

O diff de app, compose, otel e avaliadores principais contra 54f4798 ficou vazio. **Nenhum bloqueador encontrado para o fechamento técnico da revalidação.** Publicação dos documentos finais e acompanhamento do CI desse último commit permanecem ações da coordenação; esta conclusão não afirma antecipadamente que esse futuro CI já passou.

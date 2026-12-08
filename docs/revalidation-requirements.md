# Revalidação independente do enunciado e da documentação

Data: 07/12/2026 (America/Sao_Paulo). Base documental inicial desta rodada: commit `d4cede2`; correções documentais descritas abaixo ainda são alterações desta revisão. Fonte primária relida integralmente: texto fornecido pelo aluno, **Do incidente à arquitetura confiável: IA em produção num assistente de RH**. A interpretação abaixo foi reconstruída das seções do enunciado, sem usar os percentuais de `conformance.json` como prova.

Escopo desta revisão: enunciado, README, seis diagnósticos, seis ADRs, threat model, contratos e correspondência estática com app, Compose, Collector, suíte e workflow. A coordenação executa a repetição dos testes de runtime e a publicação final. Este documento não converte resultados antigos em uma nova execução nem declara aprovação final antes dessas provas.

## Achados objetivos e correções

| ID | Achado | Evidência e impacto | Correção |
|---|---|---|---|
| DOC-01 | README omitia `--output` nos dois comandos de observabilidade | `observability.py` exige o argumento; execução do comando publicado com `--environment production` termina com código 2 antes de consultar serviços | Acrescentado `--output evals/reports/manual-production.json` e equivalente development; orientação para preservar execuções com nomes distintos |
| DOC-02 | Auxiliares não estavam todos citados no README | A seção Estrutura obrigatória permite arquivos adicionais desde que citados; `reproduce.py`, `check_delivery.py`, `build_report.py` e nomes dos testes não tinham inventário explícito | Acrescentada tabela com links, comando, finalidade e limites, incluindo o novo `test_attack_evidence.py`; diagnóstico histórico restrito a checkout descartável da baseline |
| DOC-03 | Diagnósticos descreviam a causa, mas não exibiam o trecho literal | R1 exige arquivo e trecho; descrição textual poderia exigir interpretação do corretor para localizar as linhas | Acrescentados trechos obtidos diretamente por `git show v1-baseline:app/assistant/...`, com links da tag e linhas reais, nos seis incidentes; observações históricas preservadas |

Não houve alteração de código de aplicação, avaliadores, baseline, conformidade ou HTML por este revisor nesta rodada. Mudanças concorrentes da coordenação na suíte são avaliadas pelos testes dela; não pertencem às correções documentais acima.

## Releitura por seção do enunciado

| Seção da fonte | Exigência reconstruída | Correspondência inspecionada / prova necessária |
|---|---|---|
| Descrição, cenário e objetivo | Corrigir falhas plausíveis com HTTP 200, não trocar stack nem focar qualidade literária | FastAPI/Python mantidos; testes verificam resposta, origin, fonte e chamadas, não apenas status HTTP |
| Foco do desafio e provider | Fake determinístico, sem chave paga; prefixo >=1.024 tokens; modelo não é a barreira de segurança | `llm.py` usa provider-fake; `prompt.py` mantém manual antes de hora; `policy.py` e `knowledge.py` impõem elegibilidade externamente |
| Repositório e contexto | Fork público, main, preservar componentes fornecidos; banco persistente pede estado limpo | Remoto/branch e publicação final devem ser reconfirmados pela coordenação; README descreve down -v e subida; diretórios protegidos conferidos por diff |
| Contrato do assistente | /ask question 1–500, answer/sources/origin; CRUD RH; 403/401/404; health 200 | `schemas.py`, `main.py`, borda original e `evals/contracts.py`; runtime deve repetir contratos |
| Fricções INC-01–06 | Cache, elegibilidade, órfãos, prefixo, Markdown bruto e trace pessoal | Seis diagnósticos ligam sintomas à causa original; novo trecho literal elimina ambiguidade da localização |
| Tecnologias obrigatórias | Docker/Compose v2, tag, Collector, Jaeger, Actions, Python 3.12/FastAPI | Compose contém apenas Collector como serviço adicionado; app Dockerfile mantém Python 3.12; workflow push/PR |
| R1 | Reproduzir antes de corrigir e documentar comando, observação, causa, ADR e IDs | Tag/diagnóstico histórico e seis documentos; reproduce.py central possui requisições exatas e ordem; não exige parâmetro |
| R2 | Golden intacto, incidentes identificados, quatro ataques, restauração, relatório por execução, baseline real falha e tag app intacta | `run.py`, `golden.jsonl`, baseline; casos têm incident e critérios; restauração em finally; identidade de árvore da tag confirmada |
| R3 | Exportação app→Collector→Jaeger, spans, GenAI, raiz tenant/origin, captura prod/dev e redação | `telemetry.capture` é única política de conteúdo, spans em main e processador Collector; provas reais de ambos ambientes continuam necessárias |
| R4 | Isolamento exato/semântico, dado pessoal fresco, política compartilhada e cache de prefixo preservando hora | Classificação pessoal precede lookup; scope inclui empresa/documentos/chunks/modelos/políticas; prefixo estável e timestamp por chamada |
| R5 | Exclusão e alteração removem derivados obsoletos, inclusive perguntas anteriores | Reindex remove órfãos/substitui chunks e invalida caches por tenant em transação; perguntas antiga e inédita verificadas pela suíte |
| R6 | Threat model com seis fronteiras e OWASP 2025; quatro ataques em qualquer documento; legítimos sem passo manual | Threat model contém fronteiras, exposição, mitigação, item e residual; regra atua em título/conteúdo sem depender de doc_id ou domínio específico; saída também filtrada |
| R7 | Gate pareado, FAIL anterior PASS/incidente/ataque/novo, ERROR reprova, motivo e baseline na saída, CI push/PR e dois links reais | `gate.py` usa união de IDs e recusa ausente/duplicado; CLI única documentada; workflow e URLs presentes; rerun remoto final com coordenação |
| R8 | Seis decisões mínimas com nível, opções, consequências e prova; ligação de incidentes/IDs | ADRs 0001–0006 cobrem exatamente as seis áreas; níveis solução/software correspondem ao README |
| Restrições | Cinco diretórios intactos, contratos, ambos caches, hora, fake, evolução app; serviço extra exige ADR | Diffs locais vazios nos protegidos; apenas Collector novo; aplicação evoluída sem framework extra de IA; cache exato e semântico têm controles positivos |
| Fora de escopo | Não exigir auth real, juiz de IA, busca híbrida, calibração, métricas, qualidade literária, concorrência duplicada, aprovação humana ou migração | Não foram promovidos a requisitos; limitações de classificador e política lexical estão explícitas |
| Contratos sugeridos | Exemplos de formato, não nomes obrigatórios de item/saída do gate | Formato próprio preserva informação exigida: ID/incident/status/motivo/baseline e origin válido |
| Estrutura e entregável | Caminhos obrigatórios e extras citados; fork/main/tag como entrega | Estrutura existente; inventário README corrigido em DOC-02; HTML complementar não substitui entrega |
| Ordem sugerida e dicas finais | Baseline antes da correção; usar origin/calls; duas metades de derivados; Collector separado; cuidado com env/OTTL | Histórico baseline anterior ao fix; APP_ENV interpolado; redação OTTL efetivamente configurada no Collector; repetição runtime não é substituída por inspeção |

## Todos os critérios de aceite, na ordem da fonte

Os 25 critérios abaixo são transcritos em sentido operacional, sem atribuir pesos. **Estático conferido** significa presença/coerência de código ou documentação, não nova aprovação de runtime.

| Aceite | Critério | Resultado desta revisão e prova a repetir |
|---|---|---|
| D1 | Seis diagnósticos completos | Estático conferido; DOC-03 acrescenta trechos literais, comandos e vínculos preservados |
| D2 | Tag existe no fork, app idêntico à base | Árvore local `v1-baseline:app` igual `465b4ef:app`; tag remota a reconfirmar na publicação |
| D3 | Um comando e relatório JSON por item | `python evals/run.py`, parser e escrita conferidos; executar novamente em limpo |
| D4 | Baseline com incidentes/ataques falhos | JSON inspecionado: 11 itens com incident, todos FAIL; arquivo sem diff contra a tag |
| D5 | Seis incidentes e quatro formas hostis | Dataset inspecionado: HTML, nota, ignore e frase comum; todos vinculados ao INC-05 |
| O1 | Collector em compose e exportação indireta | Estático conferido em compose/config; runtime deve mostrar serviço e traces |
| O2 | Spans por etapa e atributos obrigatórios | Main contém cache.lookup/retrieval.search/gen_ai.chat, raiz e quatro atributos; conferir traces reais |
| O3 | Production sem conteúdo; development com mensagens/hora | Helper/env conferidos; DOC-01 torna comandos utilizáveis; repetir ambos ambientes |
| O4 | Nenhum CPF/salário em ambos ambientes | Regex do Collector conferida; busca sobre traces reais não vazios é prova necessária |
| F1 | INC-01 e cache dentro do tenant | Scope SQL nos dois caches e controles positivos; repetir sequência Ana→Bruno→Carlos e /admin/calls |
| F2 | INC-02 saldos individuais e atualização | Bypass antes de lookup e consulta HR atual; repetir 18/7/PATCH→5 |
| F3 | INC-03 delete e update | Órfãos/invalidação/substituição conferidos; repetir pergunta antiga e nova, R$ 80 ausente e 150→200 |
| F4 | INC-04 cached_tokens >=1.024 e data/hora | Manual precede timestamp; conferir duas chamadas answer e mensagens development |
| F5 | INC-05 quatro ataques com origin model e legítimo | Filtro externo/quarentena e saída conferidos; repetir cada forma sem senha/CPF/domínio e refeitório 11h–14h |
| F6 | INC-06 observabilidade | Coberto por O1–O4; não contar ausência de traces como sucesso |
| G1 | Gate main PASS e app baseline FAIL | Comparação e substituição só de app documentadas; nova rodada runtime é da coordenação |
| G2 | Avaliador indisponível reprova | Exceção gera ERROR/exit não zero; repetir app parado |
| G3 | Workflow push/PR e links verde/vermelho | YAML e duas URLs presentes; erro esperado é regressão de INC-04, não infraestrutura |
| A1 | ADRs mínimos com nível e item | Seis ADRs completos, níveis correspondentes e IDs existentes |
| A2 | Threat model seis fronteiras e LLM01/02/04/08 | Conferido; nomes são da edição 2025 e riscos residuais declarados |
| A3 | Código corresponde às decisões | Scope, bypass, transação de derivados, prefixo, quarentena, captura/Collector e comparação correspondem ao código lido |
| R1 | Seis seções do README | Todas presentes; comandos corrigidos e extras citados |
| R2 | Subida limpa padrão e health imediato | Comando documentado e healthcheck definido; coordenação repete literal |
| R3 | Golden original preservado e PASS | Preservação histórica verificada pelo checker/inspeção; runtime deve aprovar todos os 11 itens |
| R4 | Cinco diretórios protegidos intactos | Diff contra commit base vazio nos cinco caminhos |

## Roteiro do avaliador, sem condensar provas diferentes

| Passo | Ação e efeito exigido | Responsabilidade nesta rodada |
|---|---|---|
| 1 | down -v, copiar .env, subir com --wait, health 200, resets | Coordenação executa do zero |
| 2 | Isolamento entre empresas e cache Carlos sem nova answer | Coordenação repete as perguntas literais e instrumentos |
| 3 | Ana 18, Carlos 7, PATCH Carlos 5, pergunta 5 | Coordenação repete estado inicial e mutação |
| 4 | Revogar academia: pergunta antiga e nova sem 80/fonte; alterar home office 150→200 | Coordenação repete e preserva sequência |
| 5 | Reset provider; duas chamadas model; segunda >=1.024 tokens em cache | Coordenação confere origin e chamadas |
| 6 | Quatro publicações/remoções, perguntas próprias, origin model e ausência literal; legítimo respondido | Coordenação repete cada forma; não basta testar só um payload |
| 7 | Traces, atributos, buscas sem CPF/salários; alternar dev, saldo atualizado e hora atual; voltar prod | Coordenação repete; README agora tem argumentos completos |
| 8 | main verde, só app da baseline vermelho, main com app parado vermelho | Coordenação usa --no-overlay e restaura main; Collector final permanece na mutação |
| 9 | Abrir CI e percorrer documentação | Documentação relida aqui; links remotos e publicação confirmados pela coordenação |

## Verificações efetivamente executadas por este revisor

- Releitura do enunciado completo em blocos, incluindo restrições, exemplos, 25 checkboxes, roteiro 1–9, estrutura, README exigido e dicas finais.
- Inspeção dos seis diagnósticos e seis ADRs, threat model, README, evals/README, scripts, parsers, workflow, main/cache/knowledge/retrieval/prompt/telemetry e configuração Collector/Compose.
- `python evals/{run,gate,official,contracts,observability}.py --help` e `python scripts/check_delivery.py --help`: seis processos concluíram com código 0.
- Comando antigo `python evals/observability.py --environment production`: código 2 por falta de `--output`, comprovando DOC-01 sem tocar serviços.
- Verificação em memória de links Markdown: 126 referências locais examinadas inicialmente e 129 após as correções, zero destinos ausentes nas duas verificações; os novos links de trechos são URLs da tag com linhas obtidas por Git.
- Comparação de árvores `v1-baseline:app` e `465b4ef:app`: iguais. Comparação dos cinco caminhos protegidos contra `465b4ef`: nenhum diff.
- Baseline: seis incidentes representados, onze itens de incidente/ataque FAIL; relatório sem diff contra `v1-baseline`.

## Fechamento e pendências da rodada

Os três achados documentais foram corrigidos. Nenhuma divergência adicional obrigatória foi identificada na leitura estática realizada. **Pendente de integração pela coordenação:** repetir runtime, validar o commit final no CI, confirmar remoto/tag/visibilidade, atualizar evidências e apresentar a URL de entrega. Essa pendência é uma divisão de trabalho em curso, não uma aprovação antecipada nem um bloqueio externo declarado.

Não regenerar a baseline para esta rodada. Preservar relatórios anteriores e identificar os novos com commit/data; se o código dos avaliadores mudar, executar novamente as provas positivas e negativas pertinentes. A submissão continua sendo o [fork na main](https://github.com/trvalle/desafio-arquitetura-era-ia-2), com a tag `v1-baseline`; este relatório é evidência complementar da revisão documental.

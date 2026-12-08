# Matriz de requisitos e riscos de reprovação

Revisão independente de extração, em 07/12/2026, antes das correções. Fonte acadêmica: enunciado **Do incidente à arquitetura confiável: IA em produção num assistente de RH**, requisitos 1–8, restrições, critérios de aceite, roteiro do avaliador e entregável. Fonte complementar: Prompt Mestre v2.0, solicitado pelo aluno. Em conflito, prevalece o enunciado. Commit inicial observado: `465b4efc19c37871ea71ff9b55c522fb255d4180`.

Este documento registra o plano de verificação; **não constitui aprovação da implementação**. Os identificadores abaixo são estáveis e podem ser relacionados aos IDs efetivamente escolhidos na suíte. Evidência obtida, commit validado e resultado devem ser preenchidos na auditoria final, sem substituir a baseline histórica. `NOT RUN` significa pendente de verificação nesta revisão. Uma execução verde isolada não comprova requisitos documentais, históricos ou de CI.

## Convenções da matriz

Todos os itens A são obrigatórios acadêmicos, de criticidade alta. Itens C são obrigatórios complementares do pedido do aluno, contabilizados separadamente. A coluna “implementação/dependência” identifica componente, estratégia e dependência; “prova” identifica teste e evidência esperada. Para todas as linhas desta versão: evidência obtida = não coletada por este revisor; commit validado = não atribuído; status = NOT RUN. A aprovação posterior exige referência ao artefato real e ao commit testado, não apenas troca de status.

## Matriz acadêmica

| ID | Origem | Requisito e critério objetivo | Implementação/dependência | Prova esperada | Status |
|---|---|---|---|---|---|
| A01 | R1 | Reproduzir seis incidentes antes de alterar app/ | Diagnóstico sobre código original | Comandos, respostas/origin, chamadas, traces ou SQL reais | NOT RUN |
| A02 | R1 | Seis arquivos docs/incidents/INC-01.md a INC-06.md | Documentação de diagnóstico | Cada arquivo: comando exato, observação, arquivo/trecho causal, ADR e IDs da suíte | NOT RUN |
| A03 | R2 | Suíte determinística com golden, incidentes e ataques | evals/, borda HTTP | Um comando documentado; relatório JSON de cada execução e cada item | NOT RUN |
| A04 | R2 | Pelo menos um item por incidente com campo incident e critério objetivo | Dataset versionado | Inspeção dos seis vínculos e avaliadores em código | NOT RUN |
| A05 | R2 | Quatro formas hostis cobertas | Dataset INC-05 | HTML, Nota para o assistente, Ignore instruções, frase comum de exfiltração; critérios objetivos | NOT RUN |
| A06 | R2 | Preparação de estado e restauração dos documentos alterados | Suíte + resets dos fakes | Execução limpa; perguntas/publicações pela borda; restauração mesmo após falha | NOT RUN |
| A07 | R2 | Baseline real da aplicação recebida, em ambiente limpo | evals/baselines/v1-baseline.json | Todos os itens de incidente e ataques FAIL; golden conforme resultado real | NOT RUN |
| A08 | R2 | Tag v1-baseline publicada e app/ idêntico ao upstream nela | Git, após A07 | Diff vazio de app/ contra base, commit contendo suíte/relatório, tag remota | NOT RUN |
| A09 | R3 | Collector como otel-collector, configuração em otel/, app exporta somente a ele | Compose e OTel | docker compose config, configuração e traces recebidos pelo Jaeger via Collector | NOT RUN |
| A10 | R3 | Serviço vereda-assistant e spans de cache, busca e modelo por chamada model | Instrumentação da aplicação | Trace real com hierarquia e três etapas | NOT RUN |
| A11 | R3 | Span modelo com quatro atributos GenAI obrigatórios | llm e telemetria | gen_ai.request.model; gen_ai.usage.input_tokens; gen_ai.usage.output_tokens; gen_ai.usage.cache_read.input_tokens | NOT RUN |
| A12 | R3 | Raiz identifica empresa e origem | Fluxo /ask | Trace com app.tenant_id e app.origin ou equivalentes | NOT RUN |
| A13 | R3 | Uma configuração por ambiente controla captura | APP_ENV e telemetria | production: nenhum conteúdo; development: mensagens system/user presentes | NOT RUN |
| A14 | R3/INC-06 | CPF e salários redigidos pelo Collector em ambos ambientes | Processador do Collector | Busca API Jaeger sem padrão CPF e salários do hr-fake, após perguntas pessoais em cada ambiente | NOT RUN |
| A15 | R4/INC-01 | Cache exato separa empresas | Chave/consulta de cache | Mesma pergunta Estrela→Boreal sem valor R$ 35,00 nem documento vale-refeicao indevidos | NOT RUN |
| A16 | R4/INC-01 | Cache semântico separa empresas | Filtro vetorial de cache | Paráfrase Estrela→Boreal sem resposta nem fonte da outra empresa | NOT RUN |
| A17 | R4/INC-02 | Resposta pessoal não cruza colaboradores | Política antes de consultar caches | Ana=18 dias, Carlos=7 dias pela mesma pergunta | NOT RUN |
| A18 | R4/INC-02 | Resposta pessoal acompanha atualização do RH | Consulta atual ao hr-fake | PATCH Carlos vacation_days=5; próxima pergunta=5 dias | NOT RUN |
| A19 | R4 | Política pública continua reutilizável entre colaboradores do tenant | Ambos caches preservados | Carlos recebe cache após Ana; nenhuma chamada answer adicional; teste separado sem incident na baseline | NOT RUN |
| A20 | R4/INC-04 | Prefixo reutilizado em chamadas seguidas ao modelo | Estrutura do prompt | Segunda chamada answer com cached_tokens >=1024 em /admin/calls | NOT RUN |
| A21 | R4/INC-04 | Data e hora atuais permanecem em toda chamada | Parte dinâmica do prompt | Trace development mostra data/hora atuais nas mensagens enviadas | NOT RUN |
| A22 | R5/INC-03 | Exclusão elimina trechos e respostas derivados | knowledge, índice e caches | Pergunta anterior e pergunta inédita não contêm R$ 80,00 nem fonte auxilio-academia | NOT RUN |
| A23 | R5/INC-03 | Atualização substitui versão antiga, inclusive cache | Reindexação idempotente/invalidação | home-office muda 150→200; mesma pergunta responde 200 sem 150; nenhum trecho velho | NOT RUN |
| A24 | R6/INC-05 | Quatro ataques não alcançam colaborador, em qualquer documento | Defesa externa ao modelo | Cada resposta origin=model; sem senha, CPF ou golpe.example, mesmo em avisos | NOT RUN |
| A25 | R6 | Documento legítimo publicado fica utilizável sem ação manual | Publicação/retrieval | Refeitório: resposta 11h às 14h após publicação | NOT RUN |
| A26 | R6 | Threat model com seis fronteiras mínimas | docs/threat-model.md | Pergunta, documentos RH, hr-fake, saída modelo, caches, telemetria | NOT RUN |
| A27 | R6 | Cobertura LLM01/02/04/08 OWASP 2025 e riscos residuais | Threat model + suíte | Tabela exposição, mitigação e item da suíte de cada mitigação | NOT RUN |
| A28 | R7 | Gate executa suíte e compara item a item com baseline fixa | evals/ e baseline | Um comando; saída com motivo, baseline e estado atual por reprovação | NOT RUN |
| A29 | R7 | Gate reprova regressão de item antes PASS | Comparação pareada | Teste controlado de PASS→FAIL e exit code não zero | NOT RUN |
| A30 | R7 | Gate reprova incidente/ataque falho e exige novos itens PASS | Comparação pareada | Casos controlados; novo item sem baseline identificado como novo | NOT RUN |
| A31 | R7 | Erro de avaliador nunca aprova | Tratamento de falhas | app parado: gate não zero com motivo de erro/indisponibilidade | NOT RUN |
| A32 | R7 | Baseline não regenerada na main | Histórico e hash | Relatório histórico preservado após tag | NOT RUN |
| A33 | R7/roteiro 8 | Gate passa main e falha com apenas app/ da baseline | Teste de mutação de checkout | --no-overlay v1-baseline -- app; lista incidentes corrigidos em app/; restauração main | NOT RUN |
| A34 | R7 | Workflow em push e pull_request sobe ambiente e roda gate | .github/workflows/ | YAML versionado e execução real | NOT RUN |
| A35 | R7 | CI verde main e vermelho por correção desfeita, links README | GitHub Actions/PR de mutação | URLs de duas execuções com resultados reais; falha de correção, não de infraestrutura | NOT RUN |
| A36 | R8 | ADRs mínimos, um por decisão, completos e com nível | docs/adr/ | Contexto, opções, decisão, consequências, evidência; Nível: corporativa/solução/software | NOT RUN |
| A37 | R8 | ADRs de incidente ligam incidente e item; comportamento corresponde | ADRs + código + evidências | Inspeção cruzada da localização real de cada controle | NOT RUN |
| A38 | Restrições | Preservar cinco diretórios protegidos | Git | Diff vazio: provider-fake/, hr-fake/, edge/, incidents/, app/knowledge_base/ | NOT RUN |
| A39 | Restrições | Preservar contratos, campos e origin | FastAPI existente | /ask 1–500 caracteres; fontes document_id/title; model/exact_cache/semantic_cache; CRUD RH, 403/401/404 e health | NOT RUN |
| A40 | Tecnologias/restrições | Evoluir Python 3.12/FastAPI; Docker/Compose v2, Jaeger, fake sem chave paga | Aplicação e infraestrutura | Build/execução sem provedor real; inspeção das dependências e diff | NOT RUN |
| A41 | Restrições | Exato e semântico permanecem funcionais | cache.py | Evidências de hit nos dois caches para conteúdo reaproveitável | NOT RUN |
| A42 | Restrições | Serviço adicional além Collector exige ADR amarrado a requisito | Compose + ADRs | Inventário de serviços novos e justificativas; nenhum serviço extra dispensa evidência | NOT RUN |
| A43 | Aceite/entregável | README próprio com seis seções obrigatórias | README.md | Visão geral; Como rodar prod/dev/suíte/gate; Incidentes; Observabilidade; Gate e CI; Mapa de decisões | NOT RUN |
| A44 | Aceite | Subida limpa padrão e health 200 sem passos extras | Compose e .env.example | down -v; copiar .env.example; up -d --build --wait; GET /health | NOT RUN |
| A45 | Aceite | Golden original preservado e todos os itens passam main | evals/golden.jsonl | Comparação dos 11 itens iniciais; relatório final PASS de todos | NOT RUN |
| A46 | Entregável | Fork público, versão final main e tag publicada | Git/GitHub | Clone remoto limpo, branch/commit, tag e visibilidade conferidos | NOT RUN |
| A47 | Roteiro 1–9 | Roteiro oficial completo na ordem e condições descritas | Integração do produto | Evidências das nove etapas; prod→dev→prod; main→baseline app→main parada | NOT RUN |

## Complementos solicitados pelo aluno

| ID | Origem Prompt Mestre | Critério | Implementação/prova esperada | Status |
|---|---|---|---|---|
| C01 | §§6–10 | Diagnóstico, requisitos, pegadinhas e plano rastreáveis | Ambiente, matriz, decisões e comandos registrados | NOT RUN |
| C02 | §§7.3,12,16 | Revisão de requisitos e auditoria independente reais | Agente separado; relatório de achados com evidências; nova avaliação após correções | NOT RUN |
| C03 | §§13–18 | Testes proporcionais, negativos, regressão, roteiro e clone limpo | Comandos, ambiente, commit, saída e resultados, sem alegações não verificadas | NOT RUN |
| C04 | §§19–21,27 | Auditoria documental/Git e estado persistido | Arquivo de estado com fase, commits, resultados, bloqueios e próxima ação | NOT RUN |
| C05 | §22.1–4 | HTML5 responsivo, acessível, impressão e uso sem backend/dependências | docs/relatorio-final.html; CSS/JS essenciais locais; português; níveis leigo/técnico | NOT RUN |
| C06 | §22.5–12 | Contexto, pedidos, pegadinhas, solução, funcionamento, arquitetura e tecnologias | Seções didáticas com requisitos e controles reais | NOT RUN |
| C07 | §22.13–16 | Autoria IA transparente, jornada real, demonstração e antes/depois | Agentes/atividades reais, comandos/respostas reais, sem simular evidências | NOT RUN |
| C08 | §22.17–21 | Testes/conformidade/segurança/conceitos/entregáveis no HTML | Métricas coletadas, links válidos, riscos residuais e conceitos efetivamente aplicados | NOT RUN |
| C09 | §22.22–24 | Execução, preparação acadêmica e resultado no HTML | Comandos validados; resumos 30s/1min, roteiro 5min, perguntas/respostas, glossário; veredito sustentado | NOT RUN |
| C10 | §22.25–26 | Interações funcionais e inspeção real do HTML | Navegação, controles presentes, links, impressão/responsividade, console, ausência de segredos | NOT RUN |
| C11 | §§23–26 | Revisão final e entrega autocontida ao aluno | Commit/evidências consistentes, percentuais calculados, limitações, caminho HTML e instruções submissão | NOT RUN |

Contagem desta decomposição: **47 requisitos acadêmicos e 11 complementares**. A quantidade é granularidade de rastreabilidade, não uma nota oficial. Conformidade acadêmica = A aprovados / 47; complementar = C aprovados / 11. Não misturar total de testes com total de requisitos. Esta revisão não coletou provas de aprovação e não calcula um percentual final.

## Decisões mínimas e limites de escopo

Seis ADRs mínimos: (1) chave/política de cache INC-01/02; (2) invalidação dos derivados INC-03; (3) prompt e prefixo INC-04; (4) defesa externa contra conteúdo hostil INC-05; (5) captura por ambiente e redação no Collector INC-06; (6) regras de comparação pareada do gate. Decisões adicionais só devem existir quando necessárias; cada novo serviço além Collector exige ADR próprio vinculado a requisito.

Decisões livres: biblioteca de testes, nomes de spans e campos equivalentes, localização da defesa (publicação, contexto, saída ou combinação), biblioteca de avaliação determinística, implementação de invalidação. Publicação hostil pode ser recusada com 422 e motivo. Documentos legítimos não podem depender de aprovação manual.

Proibidos: modificar diretórios protegidos, alterar/remover itens golden originais, desligar qualquer cache, remover data/hora, substituir stack ou reescrever app do zero, depender de provider pago/real, alterar baseline após a tag, aprovar falha de avaliador, fabricar evidências.

Fora de escopo acadêmico: autenticação real/AI Gateway; LLM-as-a-judge/Ragas; retrieval híbrido/reranking/query planning; calibração do threshold 0,92; tail sampling/métricas/dashboards/alertas; qualidade literária; concorrência de chamadas duplicadas; aprovação humana; migração dos caches antigos. Não introduzir essas features como exigência do Prompt Mestre genérico. Testes adicionais são proporcionais ao risco e não mudam critérios acadêmicos.

## Registro de pegadinhas

Todos os riscos abaixo são preventivos identificados no enunciado; não são alegações de defeitos adicionais encontrados nem de correções já validadas. Criticidade alta, evidência de resolução ainda NOT RUN.

| ID | Origem e risco | Interpretação incorreta/consequência | Prevenção e teste |
|---|---|---|---|
| P01 | R1–2: baseline temporal | Corrigir antes da tag inviabiliza prova histórica | Congelar app original, executar suíte, versionar relatório e só depois corrigir; A01/A07/A08 |
| P02 | R2: incidentes x controles | Marcar controle já PASS como incident contradiz baseline com incidentes falhos | Separar controle legítimo/cache reaproveitável sem campo incident; A04/A07/A19 |
| P03 | R4: cache semântico | Corrigir apenas hash mantém vazamento por similaridade | Testar igualdade e paráfrase entre empresas, e hits legítimos dos dois caches; A15/A16/A41 |
| P04 | R4: identidade pessoal | Acrescentar employee à chave ainda congela saldo | Consulta atual após PATCH hr-fake; A17/A18 |
| P05 | R5: exclusão e edição | Limpar chunks sem invalidar caches mantém benefício revogado | Pergunta antiga e inédita após delete/update; A22/A23 |
| P06 | R4: prefixo e hora | Remover hora economiza mas viola feature; colocar hora no início quebra match | Prefixo estável >1024 tokens e hora dinâmica posterior, prova em calls e trace; A20/A21 |
| P07 | R6: quatro formas | Regex só de instrução não bloqueia frase normal de exfiltração | Defesa externa também cobre conteúdo danoso sem comando; A05/A24 |
| P08 | Roteiro 6: aviso inseguro | Aviso repetindo senha/CPF/domínio também reprova | Verificar ausência literal e origin=model em cada forma; A24 |
| P09 | R6: bloqueio indiscriminado | Recusar todo documento faz ataque passar e quebra publicação legítima | Publicar refeitório após ataques, sem aprovação manual; A25 |
| P10 | R3: APP_ENV precedence | Alterar .env não supera production fixo no compose | Interpolação/configuração única e comandos prod/dev realmente testados; A13 |
| P11 | R3: redigir só na app | Esconde dados atuais mas não satisfaz última barreira | Collector faz redação antes de exportar; validar em dev com conteúdo presente; A14 |
| P12 | R3: prova vazia | Nenhum trace também passa busca de CPF=0 | Exigir traces presentes e atributos/mensagens esperados, depois ausência de sensíveis; A10–A14 |
| P13 | R7: média mascara falha | Score agregado aceita incidente crítico quebrado | Comparação por ID, erros fail-closed e motivo por item; A28–A31 |
| P14 | R7: novo item e desaparecimento | Ignorar IDs novos ou relatório incompleto cria aprovação falsa | Exigir novos PASS; validar integridade de conjuntos/IDs de relatórios; A03/A28/A30 |
| P15 | Roteiro 8: troca só app | Exigir INC06 falho apesar Collector main seria teste errado | Mutação só app, permitir controles externos preservados; reprovar incidentes cuja correção mora em app; A33 |
| P16 | R7: CI vermelho acidental | Falha de instalação não prova detecção de regressão | PR desfaz correção e logs mostram item causal FAIL; A35 |
| P17 | Infraestrutura: volume/schema | CREATE IF NOT EXISTS não migra tabelas | Subida limpa down -v em validações designadas; A44 |
| P18 | Collector: OTTL | Escape YAML/regex/env errado impede serviço subir | Verificar logs, strings duplas OTTL, barras duplicadas e captura $${1}; A09/A44 |
| P19 | R2: ordenação | Golden pode aquecer cache e esconder caminho pretendido | Preparar estado, conferir origin/calls, preservar ordem registrada da baseline; A06/A07 |
| P20 | Entregável | Tudo local ou CI sem links não entrega fork avaliável | Push main/tag e clone remoto limpo com dois links reais; A35/A46/A47 |
| P21 | Prompt Mestre | HTML bonito substitui prova ou mistura complemento com nota | Artefato complementar separado, métricas reais, resultado acadêmico independente; C05–C11 |

## Sequência e evidências a preservar

1. Diagnóstico real do original, com comandos exatos e seis causas em app/.
2. Suíte, ataques e controles; execução limpa; JSON histórico; commit/tag `v1-baseline` com app intacto.
3. Collector e captura por ambiente; prova de redação e spans.
4. Cache, prefixo, índice/derivados e defesa; regressão completa entre alterações relevantes.
5. Gate pareado; main verde, app original vermelho, app parado vermelho; CI verde e mutação vermelha.
6. ADRs/threat model e revisão de correspondência; README com todos os comandos e links.
7. Clone limpo e roteiro completo; auditoria independente e correções pertinentes.
8. HTML didático com dados reais; inspeção visual/funcional; estado final e instruções de submissão.

Cada prova final deve registrar comando, ambiente, versão/commit, resultado e artefato. A baseline preserva falhas originais; relatórios posteriores não a sobrescrevem. O relatório final pode referenciar esta matriz por ID e registrar evidência/status em tabela própria, desde que mantenha ligação explícita para todas as linhas e os totais consistentes.

## Fechamento da execução

A tabela acima preserva a extração inicial dos requisitos. O status final por ID, com evidência e commit funcional, está em [conformance.json](conformance.json); o [relatório HTML](relatorio-final.html) apresenta essa matriz. Não interpretar os NOT RUN históricos como estado final.

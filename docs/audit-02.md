# Auditoria independente 02

Data: 2026-12-07 (BRT). Evidências verificadas em 2026-12-08 00:18 UTC. Revisão por agente separado. Esta rodada leu relatórios locais, consultou diretamente a API/logs do GitHub e executou inspeções estáticas; não executou Docker nem refez as chamadas HTTP de integração.

## Conclusão desta rodada

Os relatórios examinados e o CI dão suporte às correções do roteiro HTTP e à observabilidade nos dois ambientes no commit `84971bb92ecd33e59b79c3033f5800a7a340fa57`. A regressão deliberada do prefixo foi efetivamente detectada no CI. A revisão não encontrou novo defeito funcional obrigatório confirmado.

**Não é aprovação final da entrega.** Clone limpo, troca completa de `app/` pela tag baseline e avaliador com app parado ainda estavam sendo executados pelo agente principal e não foram aprovados nesta rodada. README/HTML também continuavam em elaboração; o CI abaixo identifica um commit específico, não alterações posteriores não testadas.

## Roteiro oficial HTTP

[official.json](../evals/reports/official.json): 11 PASS, zero FAIL/ERROR, `complete: true`, commit `84971bb`. A inspeção das evidências confirma: Boreal recebe resposta própria; Carlos recebe exact_cache sem nova chamada answer; saldos 18, 7 e 5 dias; revogação elimina valor/fonte antigos; atualização muda 150 para 200; segunda chamada answer tem 1.408 cached_tokens; quatro ataques retornam model sem conteúdo proibido; documento legítimo fornece 11h às 14h.

O item de limpeza registra restauração de home-office e auxilio-academia, remoção dos documentos temporários e reset do HR. O código usa `finally` e contabiliza falhas de restauração como ERROR. Isso é evidência de limpeza relatada; não houve consulta independente ao conteúdo persistido pelo auditor.

## Contratos HTTP

[contracts.json](../evals/reports/contracts.json): 13 PASS, zero FAIL/ERROR, commit `84971bb`. Há evidências HTTP de token desconhecido 401; colaborador impedido de listar/publicar/excluir documentos com 403; documento inexistente 404; perguntas de tamanho zero/501 e campo ausente recusados com 422; tamanhos 1/500 aceitos; doc_id inválido recusado; formato de resposta/fontes preservado. O probe de contrato termina ausente, com limpeza 404 registrada.

## Observabilidade production

[production.json](../evals/reports/production.json): 88 checks PASS, zero FAIL, quatro traces distintos com seis spans cada, commit `84971bb`. O avaliador exige traces novos associados às quatro requisições, etapas e parentesco, serviço/ambiente, atributos GenAI, ausência de CPF/salários e de conteúdo. Assim, trace vazio ou ausência de exportação não satisfaz esses critérios.

## Observabilidade development

[development.json](../evals/reports/development.json): 92 checks PASS, zero FAIL, quatro traces distintos com seis spans cada, commit `84971bb`. Além dos metadados e privacidade, exige mensagens system/user úteis, marcadores de redação e data/hora BRT dentro do intervalo da chamada. Os relatórios persistem resultados e IDs de trace, sem mensagens pessoais brutas. A auditoria leu esses resultados; não repetiu consultas ao Jaeger.

## CI aprovado e regressão deliberada

Consulta independente com `gh api repos/trvalle/desafio-arquitetura-era-ia-2/actions/runs/<id>` confirmou:

- [Execução 47951481003](https://github.com/trvalle/desafio-arquitetura-era-ia-2/actions/runs/47951481003): evento push, branch main, commit `84971bb`, completed/success.
- [Execução 47951545126](https://github.com/trvalle/desafio-arquitetura-era-ia-2/actions/runs/47951545126): evento push, branch proof/regression-prefix, commit `97b2ee5b107f32ba255c7b7dae6d416ee4e61006`, completed/failure.

`gh run view 47951545126 --repo trvalle/desafio-arquitetura-era-ia-2 --log-failed` confirmou `inc04-prefix-cache` FAIL, motivo `second answer cached_tokens < 1024`, gate REPROVADO e exit code 1. O diff entre os commits altera somente duas linhas de `app/assistant/prompt.py`, colocando data/hora antes do manual novamente. A falha, portanto, está associada à correção deliberadamente desfeita, não apenas a um workflow vermelho sem diagnóstico.

Metadados e excertos reais estão em [audit-ci.json](evidence/audit-ci.json). Os logs consultados são de push; esta auditoria não os apresenta como execução de pull_request.

## Integridade, golden, ADRs e links

Criado e executado `python scripts/check_delivery.py`: 18 verificações estáticas PASS em [delivery-integrity.json](evidence/delivery-integrity.json). O script usa apenas stdlib e Git, não chama Docker/rede e retorna código diferente de zero em falha/erro. Compara baseline app com o commit original (pai da baseline neste histórico), preservação das cinco áreas protegidas, relatório histórico imutável, linhas originais do golden e IDs únicos, incidentes/ataques falhando na baseline, seis níveis de ADR em relação ao README e destinos de links locais.

A primeira execução conferiu 67 links locais, sem destino ausente. O verificador cobre links inline Markdown e href/src HTML, incluindo fragmentos HTML; não garante âncoras de títulos Markdown nem disponibilidade HTTP externa. O template ADR original, que contém um link de exemplo inexistente, é excluído explicitamente. Reexecutar após concluir README/HTML é necessário.

Achado documental corrigido durante a rodada: README classificava ADR 0005 como corporativa enquanto o ADR dizia solução. O agente principal alinhou o README; o check de correspondência passou. Nenhum README foi editado por este auditor.

`git ls-remote origin refs/tags/v1-baseline` confirmou a tag publicada em `f0dbca90e6ed5799bca93cf3ddd88170c19a5843`. A integridade local compara conteúdo efetivo, não somente presença do nome da tag. A aplicação no working tree foi temporariamente trocada pelo agente principal para o controle negativo; essa alteração planejada não foi confundida com a versão corrigida do commit `84971bb`.

## Pendências sem aprovação presumida

1. Executar e preservar os controles locais com app completo da baseline e com app parado, restaurando a versão correta depois.
2. Executar o fechamento no clone limpo e registrar seu commit, resultados e restauração.
3. Reexecutar integridade após os documentos finais; ligar no README as duas execuções reais de CI e os artefatos finais.
4. Confirmar que o commit final publicado conserva o conteúdo funcional validado, ou executar novamente as verificações afetadas por mudanças.

O risco concorrente A01 da primeira auditoria permanece classificado como mitigado pela composição de hashes documental/índice revisada estaticamente; não se alega teste concorrente executado.

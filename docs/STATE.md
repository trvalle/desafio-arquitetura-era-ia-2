# Estado final da execução

Projeto: Vereda RH — Do incidente à arquitetura confiável.
Destino: https://github.com/trvalle/desafio-arquitetura-era-ia-2 (main).
Data de referência do usuário: 07/12/2026, America/Sao_Paulo. Evidências podem usar UTC.

## Histórico e referências

Clone inicial em pasta vazia; nenhuma alteração preexistente sobrescrita. Repositório público e fork de devfullcycle/desafio-arquitetura-era-ia-2, confirmado pela API com destino explícito. A consulta inicial com gh sem --repo resolveu o upstream e informou parent=null; aquela conclusão foi corrigida.

- Original: 465b4efc19c37871ea71ff9b55c522fb255d4180.
- Baseline: f0dbca90e6ed5799bca93cf3ddd88170c19a5843, tag pública v1-baseline; app idêntico ao original. Suíte: 14 PASS, 11 FAIL, zero ERROR.
- Correções funcionais: 84971bb92ecd33e59b79c3033f5800a7a340fa57. Seis incidentes corrigidos, 25/25 PASS.
- Regressão deliberada: 97b2ee5b107f32ba255c7b7dae6d416ee4e61006, branch proof/regression-prefix, PR #1 em draft; não integrar.
- Fechamento posterior altera documentação, evidências e ferramentas de relatório/integridade; os arquivos funcionais validados permanecem iguais.

## Validação executada

| Verificação | Resultado | Evidência |
|---|---|---|
| Gate no clone limpo | 25 PASS | [JSON](../evals/reports/clean-clone.json) |
| Roteiro oficial ordenado, clone limpo | 11 PASS, incluindo restauração | [JSON](../evals/reports/clean-official.json) |
| Contratos e limites HTTP | 13 PASS, incluindo restauração | [JSON](../evals/reports/contracts.json) |
| Telemetria production, clone limpo | 88 verificações PASS | [JSON](../evals/reports/clean-production.json) |
| Telemetria development, clone limpo | 92 verificações PASS | [JSON](../evals/reports/clean-development.json) |
| Unitários do gate/política | 12 PASS | [Auditoria](audit-01.md) |
| App completo da baseline sobre compose final | Reprovado esperado: 14 PASS, 11 FAIL | [JSON](../evals/reports/baseline-app.json) |
| App parado | Reprovado esperado: 25 ERROR, HTTP 504 | [JSON](../evals/reports/app-stopped.json) |
| Integridade Git, golden, ADRs e links | 18 verificações | [JSON](evidence/delivery-integrity.json) |
| HTML real desktop/mobile e controles | Verificado com limitações explícitas | [JSON](evidence/html-validation.json) |

Clone independente em F:/MBA/desafio-ia-clean no commit funcional; ambientes recriados com volumes limpos entre production/development. Dados de teste restaurados pelos avaliadores. App original restaurado após os controles negativos; containers do clone removidos ao concluir. Ambiente original restaurado em production, Compose saudável e GET /health retornando 200 com status ok.

## CI e publicação

[Main aprovada](https://github.com/trvalle/desafio-arquitetura-era-ia-2/actions/runs/47951481003), [push com regressão reprovado](https://github.com/trvalle/desafio-arquitetura-era-ia-2/actions/runs/47951545126), [pull_request com regressão reprovado](https://github.com/trvalle/desafio-arquitetura-era-ia-2/actions/runs/47951750142). A falha esperada foi inc04-prefix-cache, cached_tokens abaixo de 1024. Relatórios ci-*.json foram baixados dos artifacts reais. O [PR de prova](https://github.com/trvalle/desafio-arquitetura-era-ia-2/pull/1) não é a entrega e não deve ser integrado.

## Conformidade e limitações

A matriz final está em [conformance.json](conformance.json), separando 47 requisitos acadêmicos de 11 complementares. Auditorias independentes: [rodada 1](audit-01.md), [rodada 2](audit-02.md). A [rodada final](audit-03.md) confronta os resultados posteriores às pendências dessas revisões e aprova o fechamento técnico para publicação.

Não há nota prometida, medição de cobertura de linhas, benchmark de produção ou teste concorrente de publicação. O snapshot de documentos e chunks mitiga namespaces inconsistentes, mas não se alega prova universal de concorrência. Filtros lexicais são conservadores e podem rejeitar texto legítimo; ataques fora do conjunto do desafio podem exigir defesa adicional. A borda, o RH e o provider são simulados, como exigido. Nenhum serviço de IA pago foi necessário. Impressão/PDF e abertura direta file:// não foram validados visualmente; controles e layout foram inspecionados via HTTP estático local. Não há certificação WCAG.

## Submissão

Entregar somente o link público do fork na main com v1-baseline preservada. Não enviar a branch negativa. Abrir [relatorio-final.html](relatorio-final.html) para estudar arquitetura, decisões, resultados e roteiro oral. A participação de IA está declarada; revisar o conteúdo antes de apresentar. Nenhum envio ao professor foi realizado.

## Revalidação solicitada pelo aluno

O estado mais recente está em [revalidation-final.md](revalidation-final.md). Referência de avaliadores 54f4798: 16 unitários, 25 avaliações, roteiro11, contratos13 e 95 verificações por ambiente aprovados. Repetidas as provas negativas e CI/PR atualizado. Contagens anteriores acima são históricas, preservadas para rastreabilidade. Não há pendência funcional conhecida para o enunciado.

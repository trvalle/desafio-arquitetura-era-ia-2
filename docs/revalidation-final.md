# Revisão final para submissão

Nova rodada solicitada pelo aluno, com releitura direta do enunciado, revisão independente dos requisitos e auditoria adversarial dos avaliadores. A referência executada é `54f47989e5cd0f818cb71fea6d1c0fca62623a55`. App, compose e Collector permanecem iguais à aplicação aprovada anteriormente; os avaliadores e a documentação foram reforçados. Relatórios históricos foram preservados, incluindo a baseline imutável.

## O que a nova revisão corrigiu

1. README: comandos de observabilidade agora fornecem o argumento obrigatório --output; scripts auxiliares estão citados.
2. Diagnósticos: seis arquivos incluem trechos literais do código recebido, com linhas e links da tag.
3. Ataques: a suíte e o roteiro agora cruzam origin:model com exatamente uma nova chamada answer bem-sucedida no provider; um mock seguro que apenas alegava model foi reprovado.
4. Limpeza: uma publicação com resultado ambíguo tenta restaurar/remover o documento, inclusive se a neutralização falhar.
5. Privacidade: além dos quatro traces novos correlacionados, a observabilidade consulta TODOS os últimos 500 traces, sem filtro temporal, e verifica ausência global de dados sensíveis. Em production verifica também conteúdo capturado em atributos/recursos/eventos.

[Releitura completa dos requisitos](revalidation-requirements.md) · [Auditoria do código e avaliadores](revalidation-code-audit.md).

## Reexecução real em clone novo

Clone novo: `F:/MBA/desafio-ia-revalidation`, baixado do fork público. Portas liberadas encerrando o ambiente anterior. Subidas com volumes limpos, .env copiado do exemplo, Docker Compose --wait. Não foram substituídos dados protegidos nem usada chave paga. O roteiro HTTP rodou antes de qualquer golden.

| Prova | Resultado | Evidência nova |
|---|---|---|
| Unitários do gate, política e provas negativas do avaliador | 16 PASS | [Controles adversariais](evidence/revalidation-attack-probes.json), CI abaixo |
| Roteiro do professor, passos HTTP 1–6 na ordem | 11 PASS, incluindo limpeza | [JSON](../evals/reports/revalidation-official.json) |
| Contratos de autorização, formato e limites | 13 PASS, incluindo limpeza | [JSON](../evals/reports/revalidation-contracts.json) |
| Production após roteiro | 95 verificações PASS, 22 traces globais, zero CPF/salário/conteúdo | [JSON](../evals/reports/revalidation-production.json) |
| Development em nova subida | 95 verificações PASS, mensagens úteis com hora atual e redação | [JSON](../evals/reports/revalidation-development.json) |
| Gate com main e ambiente limpo | 25 PASS; exit 0 | [JSON](../evals/reports/revalidation-gate.json) |
| Gate só com app da tag, compose/Collector finais | 14 PASS, 11 FAIL; exit 1 esperado | [JSON](../evals/reports/revalidation-baseline-app.json) |
| Gate com main restaurada e app parado | 25 ERROR; exit 1 esperado | [JSON](../evals/reports/revalidation-app-stopped.json) |
| CI novo main | success: unitários, gate e ambos ambientes | [Run](https://github.com/trvalle/desafio-arquitetura-era-ia-2/actions/runs/47956084286) |
| PR negativo atualizado com avaliadores novos | failure: somente inc04-prefix-cache; 24 PASS, 1 FAIL | [Run pull_request](https://github.com/trvalle/desafio-arquitetura-era-ia-2/actions/runs/47956311556) |

Os relatórios da troca temporária de app registram HEAD54f4798, mas o conteúdo efetivamente testado nessa rodada foi app da tag, conforme passo8. Não se apresentam os FAIL/ERROR esperados como casos PASS. A aplicação foi restaurada da main ao terminar. O Compose do clone foi encerrado e o ambiente original voltou saudável em production, com /health 200.

Artifacts CI baixados e preservados como revalidation-ci-gate, revalidation-ci-production, revalidation-ci-development e revalidation-ci-negative em evals/reports. [Metadados reais das execuções](evidence/revalidation-ci.json). A branch negativa não deve ser integrada.

## Correspondência com todos os pedidos

A revisão independente mapeou R1–R8, os 25 checkboxes de aceite, roteiro1–9, estrutura, contratos, restrições e seis seções obrigatórias do README. A [matriz final](conformance.json) desdobra esses pedidos em 47 itens acadêmicos, separados dos 11 complementares; não é uma nota prevista. Nenhum requisito obrigatório ficou identificado como ausente após os testes desta rodada.

## Limites e entrega

Não há certeza matemática de ausência de qualquer defeito nem garantia de nota. A evidência cobre o enunciado e os cenários executados. Permanecem os limites declarados: provider/RH simulados, política lexical conservadora, sem certificação WCAG, teste de carga ou cobertura universal de ataques. Prévia de impressão/PDF e abertura file:// não foram validadas visualmente; relatório HTML foi inspecionado novamente via servidor local, com nova referência/contagens visíveis, filtro A47 funcionando e nenhum erro JavaScript observado.

Submeter somente https://github.com/trvalle/desafio-arquitetura-era-ia-2, branch main, tag v1-baseline preservada. Nenhuma submissão ao professor foi realizada pelo agente. Estudar o [HTML didático](relatorio-final.html), inclusive a participação declarada de IA, antes de apresentar.

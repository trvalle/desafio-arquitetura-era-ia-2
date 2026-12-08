# Auditoria independente final — rodada 03

Data: 2026-12-07 (BRT). Referência funcional: `84971bb92ecd33e59b79c3033f5800a7a340fa57`. Revisão feita por agente separado após as rodadas [01](audit-01.md) e [02](audit-02.md).

## Veredito

**Fechamento técnico aprovado para publicação**, dentro do escopo acadêmico e das limitações registradas. Nenhum bloqueador funcional obrigatório foi identificado nesta rodada. As pendências de execução da auditoria 02 passaram a ter evidências: clone limpo, roteiro oficial, telemetria nos dois ambientes, aplicação baseline e app parado.

A aprovação refere-se ao conteúdo funcional validado e ao conjunto local de documentos/evidências. No instante da auditoria, arquivos finais ainda estavam modificados ou não rastreados; sua presença na main remota depende do commit/push de fechamento pelo agente principal. Portanto, o item A46 da matriz não constitui prova de que esses arquivos finais já foram publicados. Nenhuma submissão ao professor foi realizada por este auditor.

## Verificações executadas pelo auditor

- `python scripts/check_delivery.py`: **18 PASS**, incluindo 243 destinos de links locais na primeira execução desta rodada, preservação de áreas protegidas, golden, relatório baseline, igualdade app original na tag e níveis dos seis ADRs em relação ao README. [Evidência atualizada](evidence/delivery-integrity.json).
- `python -m unittest discover -s evals -p 'test_*.py' -v`: **12 testes, 12 aprovados**, sem falhas, em 0,001 s.
- `git diff 84971bb -- app compose.yaml .env.example otel .github evals/run.py evals/gate.py evals/official.py evals/contracts.py evals/observability.py`: **saída vazia**. Os componentes funcionais e avaliadores conferidos permanecem iguais aos efetivamente validados; a troca temporária de app para o controle negativo foi desfeita.
- `git -C F:/MBA/desafio-ia-clean rev-parse HEAD`: commit `84971bb92ecd33e59b79c3033f5800a7a340fa57`. O status desse clone mostrou somente os quatro relatórios gerados como arquivos não rastreados, sem alterações rastreadas.
- Leitura e recálculo das contagens dos relatórios, da matriz JSON e das linhas de requisito do HTML. Não foi usado o total anunciado como substituto da contagem dos itens.

Nenhum Docker foi executado pelo auditor. As evidências HTTP/telemetria abaixo foram produzidas pelo agente principal e lidas nesta revisão; não são uma reexecução independente desta rodada.

## Clone limpo e roteiro oficial

| Evidência | Resultado recontado | Commit |
|---|---|---|
| [clean-clone.json](../evals/reports/clean-clone.json) | gate PASS; 25 PASS | 84971bb |
| [clean-official.json](../evals/reports/clean-official.json) | 11 PASS | 84971bb |
| [clean-production.json](../evals/reports/clean-production.json) | status PASS; 88 checks PASS | 84971bb |
| [clean-development.json](../evals/reports/clean-development.json) | status PASS; 92 checks PASS | 84971bb |

Esses resultados resolvem as pendências de clone limpo e dos dois ambientes. O roteiro inclui limpeza/restauração como item avaliável; falhas não são silenciosamente descartadas. [contracts.json](../evals/reports/contracts.json) mantém a evidência complementar de 13 itens PASS de autorização, validação, limites e forma da resposta, examinada na rodada 02.

## Controles negativos locais

[baseline-app.json](../evals/reports/baseline-app.json): gate **FAIL**, 14 PASS e 11 FAIL. Falham isolamento exato e semântico, atualização pessoal, revogação/alteração documental, prefixo, quatro ataques e captura de conteúdo em production. Os motivos apontam para o comportamento incorreto. A falha INC-06 é conteúdo capturado em production; não é necessário alegar que a redação do Collector deixou de funcionar nessa rodada.

[app-stopped.json](../evals/reports/app-stopped.json): gate **FAIL**, 25 ERROR, com HTTP 504 na checagem de health. Um serviço indisponível não foi convertido em aprovação. O campo commit desses controles registra o HEAD `84971bb`; ele não identifica sozinho o app temporariamente substituído. O cenário de execução é descrito em [STATE.md](STATE.md), e o retorno da versão funcional foi confirmado pelo diff vazio acima.

## Evidências de CI

| Artefato | Resultado |
|---|---|
| [ci-gate.json](../evals/reports/ci-gate.json) | commit 84971bb; gate PASS, 25 PASS |
| [ci-production.json](../evals/reports/ci-production.json) | commit 84971bb; 88 PASS |
| [ci-development.json](../evals/reports/ci-development.json) | commit 84971bb; 92 PASS |
| [ci-negative.json](../evals/reports/ci-negative.json) | commit 97b2ee5; gate FAIL, 24 PASS e 1 FAIL |

A única falha do artefato negativo é `inc04-prefix-cache`, por cached_tokens abaixo de 1.024. A consulta independente ao GitHub/logs da rodada 02 está preservada em [audit-ci.json](evidence/audit-ci.json). README contém links reais da main aprovada e da regressão reprovada, além do PR de prova; não se confunde branch negativa com entrega final. Esta rodada não refez consultas remotas, e a execução verde pertence ao commit funcional indicado, não a um futuro commit documental.

## Matriz, documentação e HTML

[conformance.json](conformance.json) contém **47 itens acadêmicos PASS e 11 complementares PASS**, sem IDs adicionais na contagem. O HTML contém **58 linhas de requisitos, todas PASS**, em correspondência com os totais da matriz. Todos os destinos de evidência locais estavam presentes exceto `docs/audit-03.md`, criado nesta revisão para completar C11. A integridade deve ser reexecutada depois de qualquer regeneração do HTML.

Os níveis dos ADRs concordam com o README, inclusive ADR 0005 como solução. O histórico, os comandos, as evidências positivas/negativas, a preservação da baseline e os riscos residuais estão registrados. Não foram detectadas diferenças funcionais não validadas no fechamento.

O auditor **não realizou nova inspeção visual**. [html-validation.json](evidence/html-validation.json) registra observação prévia via Chrome/CUA de layout desktop/mobile, navegação, busca/filtro, controles e cópia. A evidência de filtro menciona explicitamente uma versão preliminar; não é alegação de que o estado final ainda possui oito NOT RUN.

Antes de concluir esta revisão, o auditor leu a atualização `final_review` desse arquivo: a coordenação registra tela final 47 PASS/100%, 11/11 complementares, screenshot desktop inspecionada e console sem erros. Também leu o registro adicional de CI `47951750142`, evento pull_request, completed/failure no commit negativo, consultado pela coordenação. Essas observações adicionais são atribuídas à coordenação, sem alegar nova execução visual ou consulta remota por este auditor.

C05/C10 devem ser entendidos com as limitações explícitas: CSS de impressão e handlers foram inspecionados, mas prévia/PDF não tiveram validação visual concluída; a ferramenta recusou file:// e a inspeção ocorreu por HTTP estático local. Autossuficiência foi conferida estaticamente. Não se certificam WCAG, leitor de tela, impressão física ou abertura direta file://. Os 11 PASS complementares não devem ser usados para ocultar esses subtestes não executados.

## Riscos e ação final

Permanecem os limites documentados: filtros lexicais conservadores, falso positivo em documentos legítimos sensíveis, ausência de defesa universal contra ataques, simulações de identidade/provider/RH e ausência de teste concorrente de publicação. O A01 da auditoria 01 foi mitigado por snapshot documental/índice revisado estaticamente; não se inventa teste concorrente.

A única ação de fechamento externa a esta auditoria é publicar os arquivos finais na main, preservando o conteúdo funcional verificado, e confirmar que os links/evidências estão disponíveis no fork. A entrega ao professor continua sendo uma ação do aluno.

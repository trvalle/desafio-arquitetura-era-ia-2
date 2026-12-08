# Auditoria independente 01

Data: 2026-12-07. Escopo: leitura do enunciado original, implementação em elaboração, suíte, baseline e workflow. Revisão realizada por agente separado, sem alterar código, sem subir/parar Docker e sem executar chamadas que alterassem o ambiente compartilhado.

## Resultado e limites

Não foi identificado, pela inspeção e pelos testes unitários executados nesta auditoria, bloqueador comprovado do roteiro **sequencial** do avaliador. Isso não equivale a aprovar a entrega: esta auditoria não executou o roteiro de integração, os dois ambientes de telemetria, o gate contra a aplicação original nem o workflow remoto. Esses resultados precisam de suas próprias evidências reais.

Documentação e artefatos ainda em elaboração não foram tratados como ausências definitivas. O HEAD observado era `f0dbca90e6ed5799bca93cf3ddd88170c19a5843`, igual à tag baseline; as correções examinadas estavam no working tree. Portanto esse hash sozinho não identifica o conteúdo corrigido auditado.

## Achado A01: publicação e namespace do cache não formam um snapshot consistente

Severidade original: P2, risco de concorrência/falha intermediária; **não reproduzido pela borda nesta auditoria**. Situação: mitigado por alteração posterior revisada estaticamente nesta mesma auditoria.

Evidência no código: `knowledge.upsert_document()` confirma `documents` antes de `knowledge.reindex()`; o primeiro está em `app/assistant/knowledge.py:54`, e a rota chama os dois separadamente em `app/assistant/main.py:128`. `cache.scope_for()` calcula o namespace com os hashes de `documents` (`app/assistant/cache.py:15`), enquanto `retrieval.search()` consulta somente `chunks`. A invalidação ocorre depois da geração dos embeddings, na transação de substituição do índice (`app/assistant/knowledge.py:120`).

Interleaving possível: (1) RH grava o documento novo; (2) uma pergunta calcula o namespace novo e recupera chunks antigos enquanto reindex aguarda embeddings; (3) reindex substitui chunks e apaga caches; (4) a pergunta termina a chamada ao modelo e grava a resposta antiga no namespace novo. Uma pergunta posterior pode então receber o conteúdo antigo mesmo depois da publicação concluída. O comentário de `scope_for()` sobre respostas em voo pressupõe que elas usem o namespace antigo; nesse interleaving isso não acontece. Falha de embeddings também deixa `documents` novo e índice antigo, embora a publicação retorne erro.

Recomendação: tratar a versão publicada e seus derivados como uma unidade consistente ou serializar publicação/leitura por tenant com mecanismo que também proteja a gravação tardia. Um teste determinístico com barreiras entre commit do documento, recuperação, invalidação e gravação demonstraria o caso. O enunciado exclui a duplicação de chamadas por duas perguntas iguais concorrentes; o problema acima é outro, mas não integra o roteiro sequencial obrigatório, portanto não deve ser apresentado como falha já observada nele.

Revisão da correção: `scope_for()` passou a colher `documents.content_hash` e `chunks.doc_hash` em um único `SELECT ... UNION ... ORDER BY`, distinguindo cada origem com `kind`. Esse statement observa um snapshot consistente. O namespace de transição (documento novo, índice velho) difere do namespace estabilizado após reindex; uma gravação tardia naquele namespace não é reutilizada pelas perguntas posteriores. Isso mitiga o interleaving identificado sem serializar chamadas externas. Não foi executado teste de concorrência por este agente; a conclusão é estática. Uma publicação que falhe no embedding ainda pode deixar documento e índice divergentes, retornando erro HTTP; recuperação desse cenário não foi testada.

## Verificações executadas

- `python -m unittest discover -s evals -p 'test_*.py' -v`: **12 testes executados, 12 aprovados**, em 0,001 s. Cobrem decisões do gate e a política lexical; não cobrem banco, HTTP, Collector ou concorrência.
- `git diff v1-baseline upstream/main -- app`: saída vazia, verificando igualdade de `app/` na baseline com a referência upstream local.
- `git diff v1-baseline -- provider-fake hr-fake edge incidents app/knowledge_base evals/golden.jsonl evals/baselines/v1-baseline.json`: saída vazia, verificando preservação dessas áreas contra a tag.
- Leitura do JSON histórico: 25 itens, 14 PASS e 11 FAIL; todos os itens identificados como incidentes, incluindo as quatro formas de ataque, estão FAIL. A leitura comprova o conteúdo do artefato, não substitui reexecução histórica.
- Inspeção do gate: compara por ID, exige correção dos incidentes, protege itens antes aprovados, exige aprovação de novos itens, reprova ausência/duplicação/ERROR. Os testes unitários exercitam esses caminhos.
- Inspeção de `evals/observability.py`: exige traces novos distintos, origem/modelo, atributos GenAI, parentesco das etapas, ausência de conteúdo em production, mensagens system/user e horário atual em development, além da ausência de CPF e salários. Não foi executado por este agente.
- Inspeção do workflow: executa em push e pull_request, sobe ambiente, roda gate e testes dos dois ambientes, preserva relatórios como artifacts e encerra containers. Não foi consultado resultado remoto nesta auditoria.
- Inspeção posterior de `evals/reports/main-first.json`, produzido pelo agente principal: registra 25 PASS, zero FAIL/ERROR e gate PASS. É evidência lida de execução de outro agente, não reexecução independente nem validação das rodadas ainda pendentes.

## Pontos de atenção sem novo defeito obrigatório confirmado

A defesa de conteúdo é deliberadamente lexical e conservadora: bloqueia documentos legítimos que mencionem CPF/senha e não é defesa universal contra exfiltração ou instruções disfarçadas. As quatro formas exigidas e o domínio de ataque indicado são barrados pelo código examinado. O threat model deve declarar os limites, sem afirmar que toda prompt injection é impossível.

A captura da aplicação e a redação do Collector são mecanismos diferentes. Com production sem conteúdo, a suíte principal de privacidade pode passar mesmo se a redação estiver defeituosa; a verificação adicional de development é necessária e está prevista no workflow. A aprovação só pode ser registrada depois de sua execução real.

A detecção pessoal por palavras-chave continua limitada, como na aplicação original; o enunciado a coloca expressamente fora de escopo. Não foi classificada como defeito novo.

## Pendências para a auditoria final

Revisar o commit final, evidências de integração e observabilidade, restauração de documentos, regressão controlada, erro de avaliador, publicação da tag e links reais de CI. Confirmar correspondência entre implementação, ADRs e threat model. Nenhuma etapa não executada foi contabilizada como aprovação.

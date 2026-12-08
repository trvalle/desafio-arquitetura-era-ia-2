# 0002. Invalide todos os derivados quando a base documental mudar

Status: aceita; validação da correção registrada nos relatórios posteriores à baseline.

Data: 2026-12-07

Nível: solução

## Contexto

No [INC-03](../incidents/INC-03.md), remover um registro documental não remove todos os trechos e respostas produzidos a partir dele. Uma resposta ainda pode vir de cache; uma pergunta inédita pode recuperar um trecho órfão. Atualização também deve substituir a versão anterior.

## Opções consideradas

1. Invalidar apenas o cache: perguntas novas ainda encontram chunks órfãos.
2. Atualizar apenas o índice: perguntas antigas continuam recebendo cache antigo.
3. Reconciliar índice com os documentos atuais e invalidar ambos os caches do tenant: escolhida.

## Decisão

Publicações, atualizações e exclusões disparam reindexação da empresa. A reindexação remove trechos de documentos inexistentes e substitui os trechos de documentos alterados; só conteúdo elegível pela política é indexado. A operação invalida os caches exato e semântico da empresa. O fingerprint do [ADR 0001](0001-cache.md) acrescenta isolamento entre versões da base.

Reindexar a mesma base não pode acumular trechos antigos. Embeddings são preparados antes da substituição; a troca dos chunks e exclusão dos caches ocorre na mesma transação de banco, sem documento parcialmente indexado. A limpeza é limitada ao tenant: uma alteração da Estrela não requer apagar políticas da Boreal. Quarentena do [ADR 0004](0004-content-boundary.md) também retira os derivados do documento que deixou de ser elegível.

## Consequências

A primeira pergunta depois de uma publicação tende a chamar o modelo. Invalidar por empresa é mais simples e conservador que rastrear dependências de cada resposta. O custo de reindexar cresce com a base; apropriado para o conjunto pequeno do exercício. Migração de cache legado e chamadas duplicadas concorrentes não são requisitos. Falhas durante a chamada externa de embeddings continuam exigindo tratamento operacional; o ADR não promete atomicidade distribuída.

## Evidência

`inc03-revocation` compara pergunta anterior e inédita depois da exclusão: nenhuma pode repetir R$ 80,00 nem citar `auxilio-academia`. `inc03-update` exige a mudança de R$ 150,00 para R$ 200,00 na pergunta já feita. Ambos constam de [run.py](../../evals/run.py) e falham na [baseline](../../evals/baselines/v1-baseline.json). A suíte restaura os documentos originais em `finally`.

Comando: `python evals/run.py`, sobre Compose limpo. Conferir adicionalmente que reindexar não acumula versões no banco. Componentes: `app/assistant/knowledge.py`, `cache.py`, `retrieval.py` e rotas administrativas de `main.py`.

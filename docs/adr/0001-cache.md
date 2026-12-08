# 0001. Limite o cache ao contexto reutilizável da empresa

Status: aceita; validação da correção registrada nos relatórios posteriores à baseline.

Data: 2026-12-07

Nível: solução

## Contexto

[INC-01](../incidents/INC-01.md) atravessa a fronteira entre empresas por respostas em cache, embora o retrieval filtre tenant. [INC-02](../incidents/INC-02.md) reutiliza saldo pessoal entre colaboradores e depois de alterações no RH. A baseline registra os dois defeitos; incluir apenas employee na chave ainda manteria saldos obsoletos.

## Opções consideradas

1. Desligar caches: contraria o requisito de reutilização e perde a economia.
2. Incluir somente tenant/employee: isola parcialmente, mas não resolve atualização de dados ou base documental.
3. Escopo completo para políticas e bypass para perguntas pessoais: escolhida.

## Decisão

Classificar a pergunta pessoal antes de qualquer leitura de cache. Perguntas pessoais consultam o hr-fake na chamada e não leem nem gravam os caches de respostas. A detecção por palavras-chave existente permanece dentro do escopo do desafio.

Para políticas, o escopo de ambos os caches inclui tenant, fingerprint determinístico dos documentos e chunks ordenados, obtidos em um único snapshot SQL, modelos de chat/embedding, dimensões de embedding, top-k do retrieval e versões das políticas de resposta/segurança. O cache exato acrescenta a pergunta normalizada; o semântico restringe a consulta pelo mesmo escopo antes da busca por similaridade. O threshold continua 0,92. Não incluir employee no escopo reutilizável: colaboradores da mesma empresa devem compartilhar políticas.

## Consequências

Respostas pessoais custam uma consulta atual ao RH e uma chamada ao modelo. Fingerprint exige leitura dos documentos e muda quando a base muda, evitando que resposta derivada de outra versão seja aceita. Não fornece por si só transação distribuída entre documentos, RH e provider. A identidade depende da borda simulada; autenticação real é externa a este exercício. Classificador por pronomes não é um classificador universal de dados pessoais.

## Evidência

Baseline imutável: [v1-baseline.json](../../evals/baselines/v1-baseline.json), tag `v1-baseline`. Provas executáveis em [run.py](../../evals/run.py): `inc01-exact-isolation`, `inc01-semantic-isolation`, `inc02-personal-freshness`. Controles positivos: `policy-shared-exact-cache` e `policy-shared-semantic-cache`, incluindo ausência de nova chamada answer no provider.

Comando: `python evals/run.py`, sobre Compose limpo. Aprovação exige resultados PASS nos relatórios da versão corrigida; a decisão não transforma os FAIL históricos em PASS. Componentes responsáveis: `app/assistant/cache.py` e fluxo `/ask` em `main.py`. A invalidação é detalhada no [ADR 0002](0002-derived-state.md).

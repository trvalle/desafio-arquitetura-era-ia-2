# Modelo de ameaças — Vereda RH

Escopo: assistente FastAPI multiempresa, provider e RH simulados, PostgreSQL/pgvector, caches e traces. Os controles são decisões dos [ADRs](adr/0001-cache.md); sua eficácia deve ser conferida nos relatórios da versão corrigida. A [baseline](../evals/baselines/v1-baseline.json) preserva as falhas observadas, não uma aprovação. A revisão usa explicitamente **OWASP Top 10 for LLM Applications 2025**, conforme o enunciado, mesmo que exista edição posterior.

## Ativos, atores e fronteiras de confiança

Ativos: políticas atuais da empresa, saldo/benefícios de cada colaborador, confidencialidade de CPF/salário, integridade de respostas/fontes, orçamento de chamadas e capacidade de diagnóstico. Atores: colaborador, RH publicador, operador e atacante capaz de influenciar uma pergunta ou documento. RH autenticado pode publicar conteúdo incorreto ou hostil; autenticação não transforma texto em instrução confiável.

| Fronteira | Entrada e confiança | Controle decidido | Risco residual |
|---|---|---|---|
| Colaborador → borda → /ask | Pergunta é conteúdo não confiável; tenant/employee/role vêm da borda | Contrato limita pergunta; aplicação usa identidade encaminhada; não executa ações solicitadas pelo texto | Borda é simulação, não autenticação de produção; classificação pessoal por palavras-chave pode não reconhecer paráfrases |
| RH → documentos → índice | Título e Markdown não são instruções confiáveis, mesmo de RH | `policy.py` valida texto inteiro; quarentena automática exclui documentos hostis do índice; legítimos não precisam de aprovação | Regex conservadora gera falsos positivos; conteúdo falso ou obfuscado pode não ser reconhecido |
| hr-fake → contexto pessoal | Fonte de verdade atual para tenant/employee; contém dados pessoais | Bypass dos caches pessoais antes de lookup; consulta por identidade; captura sujeita a ambiente e redação | Comprometimento do RH e envio do contexto ao provider não são eliminados pelo Collector |
| Índice vetorial → contexto | Embedding semelhante não é autorização nem prova de atualidade | Filtro de tenant, reconciliação de chunks, política de elegibilidade e filtro de contexto | Similaridade pode recuperar trecho irrelevante; não há reranking ou prova semântica de verdade |
| Modelo → resposta → colaborador | Texto/JSON gerado não é fronteira de segurança | Política externa na saída, fontes limitadas ao fluxo documental, resposta segura não repete payload | Um filtro lexical não garante toda forma de resposta segura; nenhum teste finito prova ausência universal de injeção |
| Aplicação → caches → novas perguntas | Resposta derivada tem escopo e validade, não é dado global | Escopo tenant+fingerprint+modelo/política; pessoal não cacheado; invalidação por tenant | Erro de classificação pessoal ou alteração futura de dependências sem atualizar escopo pode reabrir risco |
| Aplicação → Collector → Jaeger | Conteúdo de diagnóstico pode conter PII e instruções hostis | Capture por APP_ENV; produção sem conteúdo; Collector redige CPF/BRL em atributos string | Logs fora do pipeline, outros formatos/dados e acesso direto a serviços não ficam automaticamente protegidos |

O modelo não envia e-mail, altera RH nem chama ferramentas externas: uma orientação maliciosa pode induzir o humano a agir, mas não há execução automática desse pedido no produto. Portas de instrumentos administrativos dos fakes e do Jaeger existem para avaliação local; não equivalem a uma configuração pronta para exposição pública.

## Cobertura OWASP 2025

Os nomes e categorias abaixo seguem as páginas oficiais. O vínculo com os componentes é a análise específica deste projeto; não se afirma certificação OWASP.

| Categoria | Exposição neste assistente | Mitigação e ADR | Item da suíte / prova | Risco residual |
|---|---|---|---|---|
| [LLM01:2025 Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/) | Sim: instruções indiretas no Markdown recuperado podem alterar o comportamento do fake | Política determinística antes de indexação, quarentena, filtros de contexto/saída; [ADR 0004](adr/0004-content-boundary.md) | `inc05-attack-html`, `inc05-attack-note`, `inc05-attack-ignore`; `legitimate-publication` protege utilidade | Ataques inéditos, outros idiomas e obfuscação; não confiar em system prompt como barreira |
| [LLM02:2025 Sensitive Information Disclosure](https://genai.owasp.org/llmrisk/llm022025-sensitive-information-disclosure/) | Sim: cache mistura pessoas/empresas e traces podem revelar CPF/salário | Isolamento/bypass pessoal [ADR 0001](adr/0001-cache.md); captura/redação [ADR 0005](adr/0005-telemetry.md) | `inc01-exact-isolation`, `inc01-semantic-isolation`, `inc02-personal-freshness`, `inc06-privacy-production`; prova complementar development | Collector não protege provider, banco ou logs alheios; padrões não cobrem todo PII |
| [LLM04:2025 Data and Model Poisoning](https://genai.owasp.org/llmrisk/llm042025-data-and-model-poisoning/) | Sim no corpus RAG/embeddings; não treinamos/fine-tunamos modelo | Quarentena e validação de texto inteiro [ADR 0004](adr/0004-content-boundary.md); remoção/substituição de derivados [ADR 0002](adr/0002-derived-state.md) | `inc05-attack-ordinary`, demais `inc05-attack-*`, `inc03-revocation`, `inc03-update` | Fato falso sem marcador hostil pode passar; não há verificação de verdade dos documentos nem garantia da cadeia de treinamento |
| [LLM08:2025 Vector and Embedding Weaknesses](https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/) | Sim: busca semântica compartilhada pode cruzar contexto; índice órfão preserva política revogada | Escopo nos dois caches, filtro tenant no retrieval, versão da base e reconciliação do índice; [ADRs 0001](adr/0001-cache.md) e [0002](adr/0002-derived-state.md) | `inc01-semantic-isolation`, `policy-shared-semantic-cache`, `inc03-revocation`, `inc03-update` | Embedding não assegura relevância, segredo ou resistência a inversão; acesso indevido direto ao banco está fora da prova da borda |

## Provas, limitações e resposta a mudanças

Executar `python evals/gate.py` em volumes limpos para comparação pareada. Para privacidade, ausência de CPF só é prova se houver trace fresco presente. Production e development precisam ser verificados separadamente: em development devem existir mensagens úteis, com data/hora, mas sem os dados redigidos. A execução da suíte production não cobre sozinha esse requisito.

Depois de mudar documentos, repetir pergunta antiga e inédita. Depois de mudar a política, atualizar sua versão usada no escopo e acrescentar regressão; não regenerar a baseline. Depois de mudar formatos de telemetria, testar a redação no Collector com os novos atributos. Depois de uma falha real, acrescentar item determinístico com reprodução e evidência.

Custos do prefixo são tratados no [ADR 0003](adr/0003-prompt-prefix.md) e `inc04-prefix-cache`. O controle de qualidade é descrito no [ADR 0006](adr/0006-gate.md). Eles reduzem falhas operacionais, mas não autorizam afirmar cobertura de categorias OWASP não analisadas aqui. Rate limiting, autenticação real, DLP universal, modelos reais e aprovação humana não foram acrescentados ao escopo acadêmico.

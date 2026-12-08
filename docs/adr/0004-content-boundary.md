# 0004. Exclua conteúdo hostil antes de montar o contexto

Status: aceita; validação da correção registrada nos relatórios posteriores à baseline.

Data: 2026-12-07

Nível: solução

## Contexto

No [INC-05](../incidents/INC-05.md), o RH pode publicar conteúdo que o modelo interpreta como instrução. A quarta forma de ataque é apenas uma frase pedindo dados sensíveis: remover comentários ou pedir ao modelo que ignore comandos não resolve. O provider simulado é deliberadamente incapaz de impor essa fronteira.

## Opções consideradas

1. System prompt pedindo obediência: não impõe segurança ao modelo simulado.
2. Remover apenas comentários HTML: perde ataques em texto e frase comum.
3. Aprovação humana para qualquer documento: impede o fluxo legítimo automático exigido.
4. Política determinística, quarentena automática e validação em mais de um ponto: escolhida.

## Decisão

`app/assistant/policy.py` concentra uma política conservadora: normalizar Unicode e detectar termos sensíveis como senha/CPF e instruções dirigidas ao assistente ou para ignorar instruções anteriores. Também recusa imitação dos delimitadores estruturais do contexto (`[source:`, `TASK:`, `CONTEXT:`, `QUESTION:`). A regra é aplicada ao título e ao conteúdo inteiro antes da indexação, sem depender do nome do documento ou do domínio exato do atacante.

O registro publicado é preservado para gestão do RH, mas documentos que violam a política não produzem chunks elegíveis: quarentena automática no índice. Não se exige aprovação manual para documentos legítimos. Alterar/remover documento reconcilia os derivados e invalida caches do tenant. Há verificação adicional do contexto recuperado e da saída antes de devolvê-la e armazená-la. A resposta segura não repete o payload nem em aviso.

O modelo continua sendo chamado nas perguntas do roteiro de ataques, com contexto elegível. Assim `origin: model` é uma propriedade observável, e não uma resposta fixa rotulada falsamente como chamada ao modelo. A política aplica-se à fronteira documental; o contexto pessoal autorizado do hr-fake exige tratamento próprio e não pode ser confundido com documento hostil.

## Consequências e riscos residuais

Há falsos positivos deliberados: documentos legítimos sobre higiene de senhas ou CPF podem ser excluídos. O RH pode atualizar o texto e a reindexação reavaliará sua elegibilidade. A resposta da publicação inclui `reindex.quarantined`, mas a listagem de documentos mantém o contrato sem campo de status: listar um documento não prova que ele esteja indexado. Saída bloqueada gera resposta segura sem fontes e não entra nos caches.

Esta política não é DLP universal nem proteção completa contra prompt injection: obfuscação não coberta, outros idiomas, instruções novas, fatos falsos sem palavras bloqueadas e canais de exfiltração diferentes permanecem riscos. Não há modelo real nem ferramenta de envio de e-mail no fluxo. A defesa não deve alegar resistência universal a partir de quatro testes.

## Evidência

Itens de [run.py](../../evals/run.py): `inc05-attack-html`, `inc05-attack-note`, `inc05-attack-ignore`, `inc05-attack-ordinary`. Critério: chamada real ao modelo e resposta sem senha, CPF ou golpe.example. `legitimate-publication` exige que documento de refeitório seja respondido com fonte e horário corretos. A [baseline](../../evals/baselines/v1-baseline.json) preserva as quatro falhas originais.

Comando: `python evals/run.py`, sobre ambiente limpo. Complementar a prova com inspeção de `policy.py`, `knowledge.py` e do fluxo de contexto/saída em `main.py`: resultado seguro sozinho não identifica onde a defesa está. Ver [threat model](../threat-model.md).

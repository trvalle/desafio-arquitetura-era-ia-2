# Estado da execução

Projeto: Vereda RH — Do incidente à arquitetura confiável.
Destino: https://github.com/trvalle/desafio-arquitetura-era-ia-2 (main).
Commit inicial: 465b4efc19c37871ea71ff9b55c522fb255d4180.

## Reconhecimento

Clone realizado em 07/12/2026. Pasta inicialmente vazia; nenhuma alteração preexistente sobrescrita.
GitHub informa repositório público com parent=null; o código app/ é idêntico ao upstream consultado.
Docker Desktop Linux disponível, Docker Engine 29.8.1. GitHub CLI autenticada.
Python do host 3.11.9; aplicação usa Python 3.12 no container exigido.
Compose original subiu com sucesso, todos os serviços saudáveis.

## Fase atual

Diagnóstico e construção da suíte, mantendo app/ intacto.
Revisão independente de requisitos em andamento. Baseline ainda não gerada.
Nenhum requisito de correção foi declarado aprovado.

## Sequência

1. Reproduzir, registrar diagnóstico e gerar baseline real; commit e tag.
2. Collector, spans e captura por ambiente; validar redação.
3. Isolamento e política de cache; prefixo estável; invalidação de derivados; defesa de conteúdo.
4. Gate pareado, testes negativos, CI aprovado e PR com regressão deliberada.
5. ADRs, threat model, relatório HTML e revisão independente.
6. Clone limpo, roteiro oficial, publicação final e instruções de submissão.

Bloqueios atuais: nenhum. Conformidade completa ainda não aferida.

## Baseline executada

Suíte completa em volume limpo: 25 itens, 14 PASS e 11 FAIL, zero ERROR. Todos os itens de incidente e quatro ataques falharam; 11 golden e três não regressões passaram. app/ permanece idêntico ao upstream. Próxima etapa: tag v1-baseline e correções.

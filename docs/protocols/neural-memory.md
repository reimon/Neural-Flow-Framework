# Protocolo Neural-Memory

## Missao

Definir um contrato opcional para recuperar contexto relevante de arquivos
versionados e do historico Git.

## Adocao

Neste repositorio, a consulta parte do indice local e dos ADRs. O Git e a
fonte de verdade para reconstruir historico e decisoes. Um adotante pode
configurar busca semantica se ela ajudar o projeto.
[ADR-015](../adr/ADR-015-retirar-referencia-azure.md)

## Contratos do backend opcional

| Contrato | Requisito |
| --- | --- |
| Indexacao | Chunks com caminho da fonte, tipo, carimbo de tempo e embedding |
| Busca | Hibrida, com top-K e filtros por tipo de fonte e sprint |
| Interface | MCP tools `query_neural_memory(question, top)` e `check_contradiction(proposal)` |
| Atualizacao | Reindex incremental configurado pelo adotante |
| Reconstrucao | Indice derivado dos artefatos versionados no Git |

O adotante pode indexar manifesto, memoria operacional, ADRs, sprints,
evidencias de sessao e historico Git. Registre contexto relevante e preserve as
regras de seguranca para segredos e dados sensiveis.

## Consulta

1. Consulte o indice de regras e os ADRs para ancorar a tarefa.
2. Com backend configurado, use `query_neural_memory` para recuperar fontes
   relevantes e `check_contradiction` para conferir possiveis conflitos.
3. Se a verificacao retornar `BLOCK`, interrompa a acao e registre o bloqueio
   para revisao humana.

## Evidencias esperadas

O repositorio deve apontar as fontes versionadas usadas na decisao. Projetos com
backend Neural-Memory tambem registram resultado da consulta e da atualizacao
do indice. Meca custos do backend escolhido antes de estimar economia.

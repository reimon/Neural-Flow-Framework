# Sprint 16 - Ponytail e atividade no dashboard

## Snapshot Operacional

- App/Escopo: `Neural-Flow, integracao opcional com Ponytail e atividade local`
- Status: `concluida`
- Tipo de trabalho: `implementacao`
- Data de inicio: `2026-11-30`
- Data planejada de conclusao: `2026-11-30`
- Data real de conclusao: `2026-11-30`
- Ultima atualizacao: `2026-11-30`
- Nivel de autonomia: `A1`
- Blocker principal: `nenhum`
- Proxima acao: `entregar a implementacao local e as evidencias ao usuario`

## FinOps de Tokens

- Token budget: `100k`
- Consumo observado: `126239`
- Alerta: budget ultrapassado no recorte de implementacao e validacao.
- Mitigacao aplicada: encerrar as mudancas de codigo e limitar o fechamento ao
  registro dos resultados e verificacao dos guards, sem ampliar o escopo.
- Fonte da medicao: deltas `last_token_usage` da sessao Codex, da autorizacao
  `2026-11-30T19:51:36.019Z` ate `2026-11-30T20:05:13.835Z`, 35 requisicoes.
  Normalizacao igual a `scripts/nf_tokens.py`. Confianca: ALTA.

## Escopo incluido

- Oferecer Ponytail no setup interativo e aceitar selecao explicita em automacao.
- Preservar a instalacao principal em caso de recusa, dependencia ausente ou falha do plugin.
- Mostrar atividade e filtrar sessoes do projeto no dashboard offline a partir da telemetria existente.
- Mostrar campos sem evidencia como sem registro e oferecer acesso local ao Board do Ponytail quando existir.

## Fora do escopo

- Aprovar hooks do Codex, importar historico externo ou alterar o Board original.
- Publicar o dashboard local ou dados de sessoes.

## Criterios de aceite

- CA-001: a escolha afirmativa executa os comandos oficiais do Codex. `--dry-run`, recusa e execucao sem terminal sem escolha explicita preservam a configuracao pessoal.
- CA-002: o instalador continua apos falha do plugin, relata o resultado e orienta a revisao dos hooks apos sucesso.
- CA-003: os filtros por periodo atualizam a atividade e a tabela de sessoes do projeto offline. Custo, duracao dos turnos e testes sem evidencia aparecem como sem registro.
- CA-004: o acesso ao Board original aparece no dashboard local quando o arquivo HTML existe e identifica seu alcance multiprojeto. Exportacoes fora do projeto e demos nao incluem o caminho do perfil.

## Checklist de Acoes

- [x] 16.1 Integrar a instalacao opcional e verificar os caminhos do Codex em ambiente descartavel.
- [x] 16.2 Integrar atividade e acesso ao Board, regerar e validar o dashboard offline.

## Evidencias de Implementacao

- 2026-11-30: `install.sh --ponytail yes` passou em projeto e perfil Codex
  descartaveis. O CLI listou `ponytail@ponytail` 5.3.3 instalado a partir do
  marketplace oficial. Em pseudoterminal, recusar preservou o perfil e aceitar
  disparou os dois comandos. O aprovisionamento dos hooks fica com o usuario.
- 2026-11-30: Chrome abriu a demo local offline em 1200, 390 e 320 px, alternou
  7, 30 e 90 dias e exibiu o rotulo da atividade em ingles. Testes do painel
  cobriram perfil `CODEX_HOME` personalizado, turno abortado sem tokens,
  recorte da sessao e disponibilidade do link apenas no painel local.
  O link abriu um Board ficticio em outra aba a partir do painel `file://`.
- 2026-11-30: `python3 -m unittest discover -s tests -q` passou com 119 testes.
  Compilacao dos scripts, analise da sintaxe Python 3.10, `bash -n install.sh`
  e `git diff --check` passaram.
- Confianca: ALTA, instalacao descartavel, navegador e testes executados.

# Sprint 17 - Integracoes obrigatorias por etapa

## Snapshot Operacional

- App/Escopo: `Neural-Flow, preparacao de integracoes e evidencia de uso`
- Status: `concluida`
- Tipo de trabalho: `implementacao`
- Data de inicio: `2026-11-30`
- Data planejada de conclusao: `2026-11-30`
- Data real de conclusao: `2026-12-30`
- Ultima atualizacao: `2026-12-30`
- Nivel de autonomia: `A1`
- Blocker principal: `nenhum`
- Proxima acao: `usar a politica nas proximas sprints do projeto`

## FinOps de Tokens

- Token budget: `200k`
- Consumo observado: `112117`
- Fonte da medicao: deltas locais do Codex no recorte de implementacao de
  `2026-11-30T20:48:15.095Z` a `2026-11-30T20:59:39.381Z`, 23 requisicoes.
  A validacao posterior usou um recorte compartilhado com a atualizacao Git.

## Escopo incluido

- Unslop para auditoria visual, EGM para revisao de arquitetura, Agent Reach para pesquisa publica e Code Review oficial do Claude para PRs.
- Preparacao por projeto e gate que exige comprovante das etapas aplicaveis. Conferencia offline das evidencias registradas.
- Compatibilidade com instalacoes greenfield, brownfield e sprints anteriores a adocao.

## Fora do escopo

- Importar sessoes de navegador, habilitar canais autenticados ou publicar comentarios em PR.
- Preencher evidencias em nome do operador ou afirmar invocacao somente pela instalacao.

## Criterios de aceite

- CA-001: toda nova instalacao configura a politica de etapas e distribui o comando de preparacao, sem sobrescrever configuracoes preexistentes.
- CA-002: o gate exige decisao de aplicabilidade por etapa e evidencia valida para etapas aplicaveis ao concluir sprint. Tambem verifica uma etapa explicitamente antes de seu fechamento.
- CA-003: a verificacao direcionada detecta mudancas no alvo local ou relatorio. O fechamento preserva a identidade historica do alvo e exige o relatorio correspondente. O PR se vincula ao SHA revisado.
- CA-004: o Agent Reach funciona em perfil isolado para pesquisa publica. O pre-commit e os guards funcionam offline.

## Checklist de Acoes

- [x] 17.1 Implementar preparacao das ferramentas e instalacao da politica.
- [x] 17.2 Implementar gate e verificar exemplos conformes e violadores.

## Evidencias de Implementacao

- 2026-12-30: a instalacao em projeto e perfis descartaveis preparou Unslop,
  EGM, Agent Reach e o plugin Code Review oficial do Claude. A leitura publica
  pelo Agent Reach produziu um recibo aprovado pelo gate direcionado.
- 2026-12-30: os testes de integracao conferiram recibo ausente, alvo alterado,
  historico preservado, SHA divergente, validador ausente, homonimo e isolamento
  de caminhos. O uso do Code Review em um PR real ainda precisa de validacao.
- `python3 -m unittest discover -s tests -q`: PASS com 130 testes.
- Confianca: ALTA. Instalacao executada e casos de aceite automatizados.

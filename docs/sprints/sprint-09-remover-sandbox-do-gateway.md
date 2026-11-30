# Sprint 9: Remover sandbox do Action Gateway

## Snapshot Operacional

- App/Escopo: `Neural-Flow Framework — politica v2 e execucao de comandos exatos`
- Status: `concluida`
- Tipo de trabalho: `implementacao`
- Data de inicio: `2026-11-27`
- Data planejada de conclusao: `2026-11-27`
- Data real de conclusao: `2026-11-27`
- Ultima atualizacao: `2026-11-30`
- Nivel de autonomia: `A1`
- Blocker principal: `nenhum`
- Proxima acao: `usar a validacao local adotada na Sprint 10`

## FinOps de Tokens

- Token budget: `100k`
- Limite de alerta: `70%`
- Consumo observado: `1331479`
- Leitura do consumo: teto do projeto em 2026-11-27, com 313 requisicoes e
  atividades de varias sprints no mesmo dia.
- Mitigacao aplicada: registrar o teto compartilhado sem somar os recortes
  das sprints do dia. A Sprint 10 encerrou a execucao pelo gateway.

## Escopo incluido

- Remover a integracao interna de sandbox e exigir o comando completo na politica.
- Preservar aprovacao interativa, auditoria e validacao de sprint.
- Validar o instalador e documentar a migracao explicita.

## Fora do escopo

- Prover isolamento externo ou alterar o CI e a infraestrutura.
- Publicar alteracoes ou executar commit, push ou deploy.

## Checklist de Acoes

- [x] 1.1 Implementar a politica v2 e remover o sandbox interno.
- [x] 1.2 Atualizar diretrizes, instalador e documentacao de migracao.
- [x] 1.3 Executar os testes e os guards pelo gateway.

## Evidencias de Implementacao

- 2026-11-30: `python3 scripts/nf_tokens.py --desde 2026-11-27 --ate 2026-11-27 --json`
  confirmou o teto de 1.331.479 tokens faturaveis. O diff historico e a retirada
  na Sprint 10 foram conferidos no Git. Confianca: ALTA - recorte e historico verificados.

- `2026-11-27`: State Protocol PASS antes da implementacao.
- `2026-11-27`: em clone descartavel, `run-gates` aprovou os oito guards e
  `run-tests` aprovou 111 testes em 213,061 s. A auditoria registrou resultado
  zero para as duas acoes, executadas sem TTY.
- `2026-11-27`: a suite confirmou a instalacao greenfield sem o modulo removido,
  a preservacao brownfield e a execucao pelo gateway apos migracao explicita.
- Confianca: ALTA - resultados observados nos comandos e na auditoria do gateway.

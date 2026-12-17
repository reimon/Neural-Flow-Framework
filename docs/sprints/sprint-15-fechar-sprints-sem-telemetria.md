# Sprint 15: Fechar sprints sem telemetria

## Snapshot Operacional

- App/Escopo: `Neural-Flow Framework - estado final das Sprints 01, 06 e 07, bloqueadas por falta de telemetria historica`
- Status: `concluida`
- Tipo de trabalho: `governanca`
- Data de inicio: `2026-12-17`
- Data planejada de conclusao: `2026-12-17`
- Data real de conclusao: `2026-12-17`
- Ultima atualizacao: `2026-12-17`
- Nivel de autonomia: `A1`
- Blocker principal: `nenhum`
- Proxima acao: `nenhuma`

## FinOps de Tokens

- Token budget: `100k`
- Consumo observado: `479456`
- Leitura do consumo: teto faturavel do projeto em 2026-12-17. O recorte diario inclui a analise de divida tecnica e toda a Sprint 14 (328733 na medicao dela); os tetos nao sao aditivos.
- Mitigacao aplicada: escopo mantido em tres itens; o dashboard nao mudou porque ja exibia `sem registro`; o template de sprint nao mudou.
- Fonte: `python3 scripts/nf_tokens.py --sprint 15 --json` (171 requisicoes do projeto, aproveitamento de cache 97,4%).

## Contexto

As Sprints 01, 06 e 07 entregaram o escopo, mas seguem `bloqueada` porque o consumo
de tokens do periodo nunca foi registrado. O guard B4
(`scripts/validate_token_budget.py`) reprova sprint `concluida` com consumo
`em andamento`, e o B2 exige valor numerico.

Em 2026-12-17, `python3 scripts/nf_tokens.py --json --dias 400` encontrou transcripts
locais apenas de 2026-12-17. Os periodos das tres sprints nao podem ser medidos nesta
estacao:

| Sprint | Periodo | Medicao disponivel |
| --- | --- | --- |
| 01 | 2026-08-08 a 2026-08-15 | parcial: a Sprint 2 registra 2.195.040 tokens faturaveis do projeto em 2026-08-10 e 2026-08-11, sem cobrir 2026-08-08 |
| 06 | 2026-09-27 a 2026-10-11 | nenhuma |
| 07 | 2026-10-12 | nenhuma |

Preencher um numero sem medicao seria fabricar evidencia (protocolo de Calibracao).

## Escopo incluido

- Decisao humana sobre o caminho de fechamento, registrada no item 15.1.
- Aplicacao da decisao nas Sprints 01, 06 e 07, com a lacuna de telemetria declarada em cada uma.
- Gate e suite de testes verdes ao final.

## Fora do escopo

- Sprint 13, bloqueada por participantes do piloto, nao por telemetria.
- Recuperar telemetria de outra estacao.
- Qualquer numero de consumo estimado sem fonte.

## Checklist de Acoes

- [x] 15.1 Registrar a decisao humana sobre o caminho de fechamento das Sprints 01, 06 e 07.
- [x] 15.2 Aplicar a decisao nas tres sprints, com a lacuna de telemetria declarada em cada uma.
- [x] 15.3 Rodar `python3 -m unittest discover -s tests` e `python3 scripts/nf_gate.py` com resultado verde.

## Criterio de pronto

- Os tres itens marcados com evidencia de execucao.
- Nenhuma das tres sprints em `bloqueada` por falta de telemetria.
- Nenhum consumo registrado sem fonte.
- Nenhum commit sem autorizacao humana explicita.

## Evidencias de Implementacao

- 2026-12-17: sprint aberta apos o fechamento da Sprint 14. Medicao local cobre so 2026-12-17.
- 15.1: o usuario escolheu a excecao formal no B4, em vez de `cancelada` ou de manter o bloqueio. Registrada no ADR-016.
- 15.1 (guard): `scripts/validate_token_budget.py` aceita `Consumo observado: sem registro` com `Justificativa da ausencia de registro`; sem ela reprova B4 na sprint concluida e B2 nos demais status. Os testes `test_consumo_sem_registro_justificado_fecha_sprint` e `test_consumo_sem_registro_sem_justificativa_reprova_b4` falharam antes da mudanca (B2 'nao e numerico') e passaram depois. Excecao documentada em `docs/protocols/token-circuit-breaker.md` e listada em `MEMORY.md`.
- 15.2: Sprints 01, 06 e 07 em `concluida`, com consumo `sem registro`, justificativa do periodo sem transcripts e nota de fechamento formal. Nenhum consumo estimado foi registrado. `.neural-flow/indice-regras.*` regerado.
- 15.3: `python3 -m unittest discover -s tests`: PASS, 118 testes. `python3 scripts/nf_gate.py`: PASS, 5 conformes e 2 sem artefato. `ruff check` e `compileall`: verdes.
- Confianca: ALTA - execucao local dos testes, do gate e do lint.

# ADR-017 - Integracoes por etapa

## Status

Aceito (Sprint 17)

## Contexto

O projeto precisa exigir o uso de Unslop, EGM, Agent Reach e Code Review
oficial do Claude quando se aplicam ao trabalho. O pre-commit valida uma
copia do stage e o CI precisa verificar evidencias em um clone limpo.

## Decisao

A politica declara a primeira sprint coberta. O guard `integracoes` exige
uma decisao de aplicabilidade para cada etapa de uma sprint concluida. Etapas
aplicaveis exigem um recibo vinculado ao relatorio versionado. A verificacao
direcionada da etapa tambem confere o alvo atual ou o HEAD informado do PR.
O instalador oferece a preparacao imediata das ferramentas. Cada etapa
tambem pode prepara-las sob demanda.

## Alternativas consideradas

Exigir todos os clientes em toda instalacao quebraria o uso offline e o
trabalho em projetos onde parte das etapas pode nao se aplicar. O instalador
ativa a politica e prepara os clientes quando o operador seleciona a etapa.

## Consequencias

O pre-commit e o CI conferem os recibos offline. O relatorio conserva a
evidencia do trabalho realizado e a equipe confere seu conteudo. Os alvos
de sprints encerradas podem evoluir sem invalidar o historico.

## Evidencia

- Data: 2026-11-30
- Autores: Codex
- Sprint de origem: Sprint 17
- Guard associado: `python3 scripts/nf_gate.py integracoes`.

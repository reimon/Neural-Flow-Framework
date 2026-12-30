# Sprint 18 - Ponytail portatil no projeto

## Snapshot Operacional

- App/Escopo: `Neural-Flow, instalacao e ativacao do Ponytail nas ferramentas do projeto`
- Status: `concluida`
- Tipo de trabalho: `implementacao`
- Data de inicio: `2026-12-30`
- Data planejada de conclusao: `2026-12-30`
- Data real de conclusao: `2026-12-30`
- Ultima atualizacao: `2026-12-30`
- Nivel de autonomia: `A1`
- Blocker principal: `nenhum`
- Proxima acao: `usar o instalador com a ativacao padrao nos projetos adotantes`

## FinOps de Tokens

- Token budget: `120k`
- Consumo observado: `65868`
- Fonte da medicao: deltas locais do Codex de `2026-12-30T15:00:56.111Z`
  a `2026-12-30T15:09:31.991Z`, 17 requisicoes.

## Escopo incluido

- Distribuir a skill e as regras oficiais do Ponytail por padrao no projeto.
- Ativar as regras para os agentes pelas portas de entrada do Neural-Flow e preservar instrucoes existentes.

## Fora do escopo

- Instalar todos os plugins nativos de todos os clientes.
- Alterar perfis pessoais no setup padrao.

## Checklist de Acoes

- [x] 18.1 Instalar e validar o Ponytail portatil no projeto.

## Integracoes obrigatorias

- interface: `nao se aplica - a mudanca trata de instalacao e instrucoes de agentes`
- arquitetura: `nao se aplica - a ativacao usa a distribuicao de skills e as portas ja existentes`
- pesquisa: `exigida`
- revisao-pr: `nao se aplica - a entrega e um checkout local sem PR`

## Evidencias de Implementacao

- O instalador ativou o Ponytail portatil v5.4.0 em um repositorio descartavel.
  `codex debug prompt-input` carregou o bloco de ativacao e `skills/list`
  encontrou a skill do projeto habilitada. A configuracao local do Claude Code
  referencia `AGENTS.md`, e as oito portas geradas apontam para as regras.
- A leitura publica pelo Agent Reach gerou `docs/evidencias/ponytail-fonte-portatil.json`
  e passou no gate `integracoes --etapa pesquisa`.
- `python3 -m unittest discover -s tests -q`: PASS com 130 testes.
- Confianca: ALTA. Instalacao descartavel, descoberta da skill no Codex e
  verificacao dos arquivos gerados. As sessoes dos demais clientes nao foram executadas.

# Sprint 14: Guards de higiene

## Snapshot Operacional

- App/Escopo: `Neural-Flow Framework - lint e compilacao no CI, MEMORY.md coerente com o registro de guards`
- Status: `concluida`
- Tipo de trabalho: `implementacao`
- Data de inicio: `2026-12-17`
- Data planejada de conclusao: `2026-12-17`
- Data real de conclusao: `2026-12-17`
- Ultima atualizacao: `2026-12-17`
- Nivel de autonomia: `A1`
- Blocker principal: `nenhum`
- Proxima acao: `nenhuma; o workflow Neural-Flow Gates segue desligado no GitHub por decisao humana e a validacao e local`

## FinOps de Tokens

- Token budget: `100k`
- Consumo observado: `328733`
- Leitura do consumo: teto faturavel do projeto em 2026-12-17, recorte diario que inclui a analise de divida tecnica que abriu a sprint; nao e consumo exclusivo da execucao.
- Mitigacao aplicada: escopo mantido nos quatro itens; o ruff foi restrito a `E9` e `F` para evitar 133 correcoes de estilo fora do escopo; a proxima sprint deve registrar a medicao no inicio para separar a analise da execucao.
- Fonte: `python3 scripts/nf_tokens.py --sprint 14 --json` (83 requisicoes do projeto, aproveitamento de cache 94,9%).

## Contexto

A analise de divida tecnica de 2026-12-17 encontrou duas diretrizes sem guard:

- `AGENTS.md` secao 4 exige lint e build antes de "pronto", mas o workflow
  `.github/workflows/neural-flow-gates.yml` roda apenas `unittest` e o gate.
- `MEMORY.md` declara "8 validadores" e "8 guards", mas `nf_gate.py --list`
  registra 7. A secao 6 lista 5 dos 15 ADRs e a pendencia do ADR-005 aponta
  para a Sprint 3, que foi cancelada. Nenhum guard detecta essa deriva.

## Escopo incluido

- Lint (`ruff check`) e compilacao (`python -m compileall`) dos scripts, testes e laboratorio no job `testes` do CI.
- Correcao dos numeros, da lista de ADRs, da data de validacao e da pendencia do ADR-005 em `MEMORY.md`.
- Teste que compara a contagem de guards declarada em `MEMORY.md` com o dicionario `GUARDS` de `scripts/nf_gate.py`.

## Fora do escopo

- Baixa ou migracao de state da infra Azure legada em `infra/terraform/` (decisao humana separada).
- Refatoracao de `scripts/nf_dashboard.py`.
- Decisao sobre o ADR-005 e sobre as sprints bloqueadas 01, 06, 07 e 13.
- Dependencia externa nos scripts instalados no projeto alvo (ADR-002): o ruff roda so no CI deste repositorio.

## Checklist de Acoes

- [x] 14.1 Adicionar `ruff check` e `python -m compileall` ao job `testes` do CI, com a arvore atual passando.
- [x] 14.2 Escrever o teste da contagem de guards em `MEMORY.md` e ve-lo falhar contra o texto atual.
- [x] 14.3 Corrigir `MEMORY.md` (contagem, ADRs, data, pendencia do ADR-005) ate o teste passar.
- [x] 14.4 Rodar `python3 -m unittest discover -s tests` e `python3 scripts/nf_gate.py` com resultado verde.

## Criterio de pronto

- Os quatro itens marcados com evidencia de execucao.
- Suite de testes e gate verdes.
- Nenhum commit sem autorizacao humana explicita.

## Evidencias de Implementacao

- 2026-12-17: sprint aberta a partir da analise de divida tecnica.
- 14.1: `ruff.toml` com `select = ["E9", "F"]` e `target-version = "py310"`; passos `Lint (ruff)` (ruff 0.17.8 fixado) e `Compilacao` no job `testes`. O conjunto padrao do ruff 0.17 acusava 133 achados, a maioria de estilo; `E402` e proposital nos scripts que ajustam `sys.path`. Os 7 achados `F` foram corrigidos sem mudar comportamento: imports sem uso em `nf_dashboard.py`, `nf_install.py` e `nf_tokens.py`; chaves `"Arquivo"` e `"Atualizado em "` repetidas com o mesmo valor em `nf_dashboard.py`; variavel `nomes` sem uso em `validate_module_spec.py`. `ruff check scripts tests laboratorios`: All checks passed. `python -m compileall -q scripts tests laboratorios`: exit 0.
- 14.2: `tests/test_memoria.py` compara validadores e guards declarados na linha `| Guards |` de `MEMORY.md` com `len(GUARDS)`. Contra o texto anterior falhou com `AssertionError: 8 != 7`.
- 14.3: `MEMORY.md` com 7 validadores e 7 guards, os 15 ADRs listados com a superacao de cada um, validacao em 17-12-2026, pendencia do ADR-005 com sprint alvo a definir e lint e compilacao na descricao do CI. `.neural-flow/indice-regras.*` regerado (P5 apontou o indice desatualizado). `tests.test_memoria`: OK.
- 14.4: `python3 -m unittest discover -s tests`: PASS, 116 testes. `python3 scripts/nf_gate.py`: PASS, 5 conformes e 2 sem artefato. Fixture violadora sai 1; fixture conforme sai 0.
- Confianca: ALTA - execucao local de lint, compilacao, testes, gate e fixtures. O CI no GitHub ainda nao rodou: depende de commit autorizado.

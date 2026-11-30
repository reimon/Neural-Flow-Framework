# Instalar o Neural-Flow no meu projeto

Para praticar Python e abrir seu primeiro PR, comece pelo [laboratório Vagas da oficina](../laboratorios/vagas-da-oficina/README.md).

## 1. Instale o kit

Tenha Git, Bash e Python 3.10+ disponíveis. Baixe ou clone o Neural-Flow e abra
um terminal na pasta do **projeto que receberá o kit**. Substitua o caminho
abaixo pelo caminho do arquivo no seu computador. Esta instalação funciona
offline com uma cópia local do framework.

```bash
bash "/caminho/do/Neural-Flow-Framework/install.sh" --smoke-gate no
python3 scripts/nf_gate.py --list
python3 scripts/nf_gate.py
```

O instalador copia os validadores, prepara a governança e valida o resultado.
No terminal, `conforme` indica que o guard conferiu seus artefatos.
`sem artefato` indica que o projeto ainda não tem o que aquele guard verifica.
Uma violação aparece como `falhou`, com o código da regra e sua localização.

## 2. Veja uma regra funcionar

Em um **projeto de prática recém-instalado**, abra a sprint criada pelo
instalador: o arquivo `sprint-01.md` na pasta `docs/sprints/` do projeto alvo. Anote os valores atuais. Em
**Escopo incluido**, acrescente um item fictício “rotacao de segredo” e mude
**Nivel de autonomia** de `A1` para `A3`. Salve e rode:

```bash
python3 scripts/nf_gate.py sprint
```

Procure `[S4]`: a regra exige supervisão para esse escopo. Volte a autonomia
para `A1` e repita o comando. Confira o resultado `sprint: conforme` e retire
o item fictício. Esse exercício só altera a descrição da sprint.

## 3. Escolher o proximo protocolo (1 min)

Ligue um de cada vez, na ordem em que doer menos:

| Quero que o agente... | Crie | Guard que passa a valer |
| --- | --- | --- |
| Nao comece sem plano validado | `docs/sprints/*.md` | `sprint` |
| Nao estoure orcamento de tokens em silencio | Secao FinOps na sprint | `budget` |
| Nao contradiga decisao ja tomada | `docs/adr/ADR-001-*.md` | `adr` |
| Nao invente dado de dominio | `docs/modulos/*/spec.md` | `spec` |
| Nao aponte para arquivo que nao existe | (ja vale) | `context` |
| Declare o quanto tem certeza | `build/PLANO.md` + `DIARIO.md` | `calibration` |

Rode so o que interessa:

```bash
python3 scripts/nf_gate.py adr spec
```

## Ajuste fino

`.neural-flow.json` na raiz do projeto:

```json
{
  "spec_sections": ["Proposito", "Dominio de dados", "Invariantes", "Criterios de aceite"],
  "spec_globs": ["docs/modulos/*/spec.md"]
}
```

Globs de sprint e ADR tambem sao configuraveis por linha de comando:

```bash
python3 scripts/nf_gate.py --help
python3 scripts/validate_sprint_state.py --glob 'planning/sprints/*.md'
```

## Onde ler mais

| Voce quer | Leia |
| --- | --- |
| Entender a filosofia | `README.md` |
| A regra completa de cada protocolo | `docs/protocols/README.md` |
| Como construir um projeto do zero | secao "Ordem de Construcao" no `README.md` |
| O que cada codigo de erro significa | o protocolo citado no rodape da mensagem |

## Problemas comuns

**O hook nao roda.** `git config core.hooksPath` e por clone — cada pessoa do time precisa
rodar. Por isso o CI existe: guard que depende de configuracao de maquina nao e guard.

**Guard reclama de um arquivo que e exemplo.** Arquivos com `TEMPLATE NEURAL-FLOW` no
cabecalho sao ignorados. Se for outro caso, ajuste o glob em `.neural-flow.json`.

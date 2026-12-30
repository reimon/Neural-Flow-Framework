<h1 align="center">Neural-Flow Framework</h1>

<p align="center"><strong>Desenvolva com IA e comprove o que foi entregue.</strong></p>

<p align="center">
  Um kit para definir o escopo das mudancas, validar as regras do projeto e registrar decisoes e evidencias no Git.
</p>

<p align="center">
  <a href="#instalacao"><strong>Instalar no meu projeto</strong></a> ·
  <a href="laboratorios/vagas-da-oficina/README.md">Praticar com Python e GitHub</a> ·
  <a href="#dashboard">Conhecer o dashboard</a>
</p>

<p align="center">Python 3.10+ · <a href="LICENSE">Licenca MIT</a></p>

<a name="o-que-voce-ganha"></a>
<a name="o-problema-que-ele-resolve"></a>

## O problema que o Neural-Flow resolve

A IA escreve codigo rapidamente. Quando requisitos, aprovacoes e resultados de testes
ficam espalhados em conversas, a proxima pessoa que assume a tarefa precisa descobrir
o que foi decidido, ate onde pode mudar o projeto e se a entrega foi verificada.

| Problema no dia a dia | Como o Neural-Flow ajuda |
| --- | --- |
| Uma decisao fica em uma conversa que o proximo agente nunca viu. | Registre a decisao em um ADR e consulte o indice de regras para encontrar o que esta vigente. |
| O agente comeca a alterar arquivos sem um escopo claro. | Declare o escopo e o nivel de autonomia na sprint. O guard acusa escopo sensivel sem supervisao adequada. |
| Uma tarefa aparece como concluida, mas a equipe nao encontra o teste. | Registre o comando e o resultado na entrega. Os guards verificam a presenca das evidencias exigidas nos artefatos aplicaveis. |
| As sessoes de IA consomem mais tokens do que o planejado. | Declare um orcamento, acompanhe o consumo registrado e documente a mitigacao quando o limite for excedido. |

> [!NOTE]
> **Exemplo.** Se uma sprint inclui rotacao de segredos e esta marcada para execucao
> autonoma (`A3`), o guard `sprint` reprova com o codigo `S4`. A equipe ajusta o nivel
> de supervisao e roda a verificacao novamente. O [guia de instalacao](docs/GETTING-STARTED.md)
> mostra como reproduzir esse resultado em um projeto de pratica.

<a name="comece-em-5-minutos"></a>

## Instalacao

Tenha **Git, Bash e Python 3.10+**. Para experimentar, rode os comandos em uma pasta
onde os diretorios `Neural-Flow-Framework` e `meu-projeto` ainda possam ser criados.

```bash
git clone https://github.com/reimon/Neural-Flow-Framework.git
bash Neural-Flow-Framework/install.sh --target ./meu-projeto --smoke-gate no
cd meu-projeto
python3 scripts/nf_gate.py
python3 scripts/nf_dashboard.py --open
```

- **Projeto existente.** Aponte `--target` para o repositorio que vai receber o kit. Por
  padrao o instalador preserva o conteudo existente e informa as colisoes. Acrescente
  `--dry-run` para conferir o plano de instalacao antes de gravar.
- **Projeto novo.** O instalador prepara a sprint inicial, os modelos de especificacao
  e o roteiro `COMECE-AQUI.md`.
- **Ponytail no projeto.** O setup instala e ativa por padrao as regras portateis para
  os agentes do repositorio. As portas de entrada apontam para `AGENTS.md` e as skills
  ficam em `.agents/skills/ponytail/` e `.claude/skills/ponytail/`. `--ponytail yes`
  tambem instala o plugin nativo do Codex. `--ponytail no` pula a instalacao do Ponytail.
  [Instalacao oficial do Ponytail](https://github.com/DietrichGebert/ponytail/blob/main/INSTALL.md)
- **Primeiro contato com programacao.** O laboratorio ensina a corrigir um erro em
  Python, rodar testes e abrir um pull request no seu fork.

[Seguir o guia de instalacao](docs/GETTING-STARTED.md) · [Abrir o laboratorio Vagas da oficina](laboratorios/vagas-da-oficina/README.md)

## Como funciona

1. **Planeje.** Registre objetivo, escopo, autonomia e criterios de aceite em arquivos
   Markdown versionados. As instrucoes instaladas para ferramentas como Codex, Claude
   Code, Gemini CLI e GitHub Copilot apontam para o mesmo `AGENTS.md`.
2. **Valide.** Rode `python3 scripts/nf_gate.py` para executar os guards, os validadores
   automaticos do framework. Com o hook habilitado, o pre-commit verifica os arquivos
   preparados para o commit. O workflow do GitHub Actions roda os guards novamente no PR.
3. **Registre o resultado.** Guarde o comando executado e o resultado observado.
   Atualize a sprint e registre as decisoes que precisam acompanhar o repositorio.

O guard `integracoes` cobra evidencia de Unslop, EGM, Agent Reach e do Code Review
oficial do Claude nas etapas aplicaveis. O setup instala a politica no projeto.
Use `--preparar-integracoes` para baixar as ferramentas no setup ou prepare cada
uma quando for usada. [Protocolo de integracoes obrigatorias](docs/protocols/integracoes-obrigatorias.md)

![Fluxo do Neural-Flow. Os guards conferem os artefatos do projeto no pre-commit e no CI. Os resultados alimentam a evidencia, as divergencias e a memoria.](docs/img/arquitetura.svg)

## Dashboard

O painel reune sprint ativa, progresso, pendencias, resultados dos guards e orcamento
de tokens. Quando ha telemetria local do Claude Code ou do Codex para o projeto, o
painel mostra o consumo medido perto do valor declarado na sprint.

```bash
python3 scripts/nf_dashboard.py --open
```

O comando gera `.neural-flow/dashboard.html`, um arquivo que pode ser aberto offline
e reflete o estado do projeto no momento da geracao. Para conhecer o painel sem
instalar o kit, baixe o [HTML de demonstracao](docs/dashboard-demo.html) e abra-o no navegador.

Em **Operacao > Atividade dos agentes**, filtre o consumo diario e as sessoes do
projeto. A geracao padrao oferece 7 e 30 dias. Use `--dias 90` ao gerar para incluir
90 dias. O tempo por sessao usa a duracao registrada nos turnos do Codex. Campos sem
evidencia exibem `sem registro`.

Quando o Board local do Ponytail existir, **Abrir Board do Ponytail** abre a pagina
original, que reune os projetos registrados pelo plugin no Claude Code. O link
funciona no dashboard aberto como arquivo local. Exportacoes para fora do projeto
e demonstracoes geradas com `--gerado-em` omitem o caminho pessoal. [Board do Ponytail](https://github.com/DietrichGebert/ponytail#new-in-53-the-band)

<details>
<summary>Guardar um relatorio dos guards e abrir no painel</summary>

```bash
python3 scripts/nf_gate.py --format json > resultado.json
python3 scripts/nf_dashboard.py --relatorio-guards resultado.json --open
```

O relatorio mostra arquivos verificados, achados com codigo e localizacao quando
disponivel, e motivos de omissao ou erro. O painel aceita relatorios com reprovacoes.

</details>

## Verificar os documentos do projeto com IA

Depois de instalar, rode o diagnostico para identificar lacunas nos documentos do
produto. Ele cobre requisitos de produto (PRD), requisitos tecnicos (TRD), fluxo do
app, UI/UX, esquema de backend e plano de implementacao.

```bash
python3 scripts/nf_product_docs.py --root .
python3 scripts/nf_dashboard.py --root . --open
```

<details>
<summary>Copiar uma mensagem para o seu assistente de IA</summary>

```text
Analise a documentacao deste projeto usando o Neural-Flow. Verifique quais arquivos
correspondem ao PRD, TRD, Fluxo do App, UI/UX Design, Esquema Backend e Plano de
Implementacao. Confira o conteudo de cada candidato e aponte lacunas. Quando
houver mais de um candidato para o mesmo papel, apresente as opcoes e aguarde
minha escolha antes de mapear o documento.

Rode o diagnostico, explique os resultados e gere o dashboard atualizado.
Preserve os documentos e o status de aprovacao. Ao terminar, mostre o caminho
do dashboard e indique a proxima acao a partir das lacunas encontradas.
```

</details>

Se um documento existente precisar de mapeamento explicito, configure seu caminho e
suas secoes em `.neural-flow.json`. Os exemplos de cada documento ficam disponiveis no
painel. [Consultar o protocolo de documentacao do produto](docs/protocols/product-documentation.md)

## Guards executaveis

Rode `python3 scripts/nf_gate.py --list` para ver os validadores instalados ou
`python3 scripts/nf_gate.py sprint adr` para selecionar alguns deles.

| Guard | O que verifica | Protocolo |
| --- | --- | --- |
| `sprint` | Estado da sprint, fronteiras do escopo e supervisao de tarefas sensiveis | [Estado](docs/protocols/state-protocol.md) |
| `budget` | Orcamento, consumo declarado e mitigacao de estouro | [Circuit Breaker de Tokens](docs/protocols/token-circuit-breaker.md) |
| `context` | Referencias, fontes de decisoes e evidencias de sprints concluidas | [Vetor de Contexto](docs/protocols/context-vector.md) |
| `adr` | Numeracao, referencias e relacoes entre decisoes de arquitetura | [Governanca de ADRs](docs/protocols/adr-governance.md) |
| `spec` | Secoes obrigatorias, invariantes e criterios de aceite | [Spec-First](docs/protocols/spec-first.md) |
| `calibration` | Confianca declarada e verificacoes registradas no loop | [Calibracao](docs/protocols/calibration.md) |
| `agentes` | Portas de entrada, indice de regras e skills obrigatorias | [Portas de Entrada](docs/protocols/agent-entrypoints.md) |

`conforme` significa que o guard verificou os artefatos e aprovou. `sem artefato`
indica que o projeto ainda nao tem o que aquele guard verifica. `falhou` vem com o
codigo da regra e o local do achado, quando disponivel.

<details>
<summary>Integrar com Git e validadores do seu projeto</summary>

- **Hook local.** Cada clone precisa ter o hook habilitado. Em clones que usam o
  hook do Neural-Flow, rode `git config core.hooksPath .githooks`. Se ja existe
  outro hook, confira os avisos da instalacao antes de mudar a configuracao.
- **Guards proprios.** Ajuste caminhos e secoes em `.neural-flow.json`. O campo
  `guards` pode registrar o comando de um validador do projeto.
  [Ver os ajustes do kit](docs/GETTING-STARTED.md#ajuste-fino)
- **smoke-gate.** A instalacao rapida usa `--smoke-gate no` para ligar so o kit
  principal. O instalador tambem pode configurar a integracao MCP e, em projetos
  com `package.json`, a dependencia e o workflow de auditoria.
  [Consultar o smoke-gate](https://github.com/reimon/smoke-gate)

Este exemplo registra um validador local para o guard `spec` em `.neural-flow.json`.

```json
{
  "guards": {
    "spec": {
      "comando": ["python3", "scripts/validate_module_spec.py", "--module", "{modulo}", "--root", "docs/modulos"],
      "por_modulo": "docs/modulos/modulo-*"
    }
  }
}
```

Com `por_modulo`, o gate chama o comando para cada pasta encontrada e preenche
`{modulo}` com o numero extraido do nome da pasta. Uma falha do comando reprova o gate.

</details>

## Ordem de Construcao de um Projeto Novo

Use o roteiro `COMECE-AQUI.md` criado pelo instalador. Especifique o primeiro
modulo, identifique o que pode reutilizar, planeje a implementacao com criterios de
aceite, execute os testes e registre as evidencias na sprint. [Ver a ordem detalhada nos protocolos](docs/protocols/README.md#ordem-de-execucao-num-projeto-novo-a-ordem-importa-mais-que-a-ferramenta)

## Referencia

| Quero consultar | Onde encontrar |
| --- | --- |
| O metodo e o fluxo de trabalho | [Manifesto](docs/Manifest-Dev-AI.md) · [Protocolos e auditoria](docs/protocols/README.md) |
| As regras vigentes e suas fontes | [Indice de regras](.neural-flow/indice-regras.md) · [ADRs](docs/adr/) |
| Os arquivos que o kit instala | [Kit de adocao](#kit-de-adocao-em-novo-projeto) · [Instalador](scripts/nf_install.py) |
| A busca na memoria do projeto | [Neural-Memory](docs/NEURAL-MEMORY.md) · [Protocolo de memoria](docs/protocols/neural-memory.md) · [Retirada da referencia Azure](docs/adr/ADR-015-retirar-referencia-azure.md) |
| As mudancas entre versoes | [Changelog](CHANGELOG.md) |

### Kit de Adocao em Novo Projeto

| No projeto | Para que serve |
| --- | --- |
| [`AGENTS.md`](templates/AGENTS-template.md) e [`AI_SAFETY.md`](templates/AI_SAFETY-template.md) | Regras compartilhadas pelos agentes, limites de atuacao e acoes que exigem aprovacao. |
| [`MEMORY.md`](templates/MEMORY-template.md) e [ADRs](templates/adr-template.md) | Decisoes, padroes e solucoes disponiveis entre sessoes. |
| [Sprints](templates/sprint-template.md), [specs](templates/spec-modulo-template.md) e [documentos de produto](templates/product-docs/) | Escopo, requisitos, criterios de aceite e evidencias. |
| [`nf_gate.py`](scripts/nf_gate.py), [pre-commit](templates/githooks/pre-commit) e [workflow](.github/workflows/neural-flow-gates.yml) | Validacoes sob demanda, no commit e no GitHub Actions. |
| [Skills](templates/skills/) e [arquivos do loop](templates/loop/) | Roteiros para os agentes e modelos para plano, diario e divergencias. |

## Contribuindo

Consulte o [indice de regras](.neural-flow/indice-regras.md) e as [diretrizes do
repositorio](AGENTS.md) antes de propor uma mudanca. No pull request, descreva o
problema observado e indique o que foi verificado.

```bash
python3 -m unittest discover -s tests
python3 scripts/nf_gate.py
git diff --check
```

O padrao de commit do repositorio e `Sprint N - <descricao>`. Regenere o dashboard,
o diagrama e o indice de regras pelos seus scripts de origem quando alterar suas fontes.

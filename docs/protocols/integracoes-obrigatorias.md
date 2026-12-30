# Integracoes obrigatorias por etapa

O instalador ativa o guard para novas sprints. Use `--preparar-integracoes` para
baixar as ferramentas durante a instalacao. As etapas tambem podem ser
preparadas individualmente com `python3 scripts/nf_integracoes.py preparar ETAPA`.
Em um repositorio existente, o arquivo `docs/integracoes-neural-flow.json`
preserva o historico anterior a adocao. Reinstalar preserva a data de corte,
representada pelo numero da primeira sprint coberta.

| Etapa | Ferramenta | Quando usar | Alvo da evidencia |
| --- | --- | --- | --- |
| `interface` | [Unslop](https://github.com/heydamir/unslop) | Auditar visualmente uma mudanca de interface e conferir a versao entregue | Arquivo da tela ou artefato revisado |
| `arquitetura` | [Elephant Goldfish Model](https://github.com/google/elephant-goldfish-model) | Revisar a especificacao antes de implementar uma mudanca estrutural | Arquivo da especificacao revisada |
| `pesquisa` | [Agent Reach](https://github.com/Panniantong/Agent-Reach) | Consultar fonte publica quando o escopo requer pesquisa externa | URL publica efetivamente consultada |
| `revisao-pr` | [Code Review oficial](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/code-review) | Revisar o PR e tratar os achados antes do aceite | URL do PR e SHA do HEAD revisado |

## Preparar e usar

- `interface` instala a skill Unslop no projeto para Codex e Claude Code, com
  as referencias e a atribuicao de Damir Sokolovsky. Abra uma sessao nova e
  rode `$unslop` no Codex ou `/unslop` no Claude Code com a tela a revisar.
- `arquitetura` instala o plugin completo EGM. Se houver dois clientes,
  a preparacao usa Codex por padrao. Use `--agente claude` para escolher
  Claude Code. No Codex, inicie uma nova sessao e selecione `egm-review`.
  No Claude Code, use `/egm:egm-review` com a especificacao. Registre os achados
  e a decisao tomada antes de implementar.
- `pesquisa` usa `uv` para preparar o Agent Reach em `.neural-flow/agent-reach/`,
  um perfil e diretorio de ferramentas locais ao projeto. O comando abaixo
  usa a leitura publica do Agent Reach via Jina. Separe resultados por fonte
  e confira a licenca antes de versionar conteudo de terceiros.
- `revisao-pr` instala `code-review@claude-plugins-official` no escopo do projeto
  com o Claude Code. Abra uma nova sessao e use `/code-review` no terminal.
  Use o SHA real do PR, disponivel em `gh pr view --json headRefOid -q .headRefOid`.
  O acesso ao GitHub, a abertura do PR e comentarios seguem as autorizacoes
  do usuario e do cliente.

```bash
python3 scripts/nf_integracoes.py preparar pesquisa
mkdir -p docs/evidencias
python3 scripts/nf_integracoes.py ler-publico https://example.com/ > docs/evidencias/fonte.json
```

## Registrar e verificar

Inclua na sprint uma secao com a decisao de cada etapa. Use `exigida` para toda
etapa aplicavel. Justifique os outros casos pela natureza da tarefa.

```markdown
## Integracoes obrigatorias

- interface: `exigida`
- arquitetura: `nao se aplica - o contrato e o armazenamento da tela permanecem iguais`
- pesquisa: `nao se aplica - os requisitos ja constam da especificacao do projeto`
- revisao-pr: `exigida`
```

Para Unslop, EGM e Code Review, salve a saida da ferramenta e a decisao em
`## Resultado` de um relatorio Markdown. Na secao `## Execucao`, registre
`- Ferramenta: unslop`, `egm@egm` ou `code-review@claude-plugins-official`,
`- Alvo:` com o arquivo ou URL do PR e, para PR, `- Revisao:` com o SHA revisado.
Para Agent Reach, use o JSON produzido por `ler-publico`. Preserve o arquivo
e gere o recibo apos a execucao.

```bash
SPRINT=docs/sprints/sprint-23.md
python3 scripts/nf_integracoes.py registrar interface --sprint "$SPRINT" \
  --alvo src/tela.tsx --relatorio docs/evidencias/unslop.md
python3 scripts/nf_gate.py integracoes --sprint "$SPRINT" --etapa interface
```

Em `revisao-pr`, passe `--revisao SHA` no registro e `--revisao SHA_ATUAL` na
conferencia da etapa. Um HEAD diferente requer nova revisao e novo recibo.
Confira o recibo local antes do aceite. Para manter o HEAD revisado, versione
o recibo do PR e seu relatorio no fechamento da sprint apos o merge. Versione
os demais recibos de `docs/evidencias/integracoes/` junto com seus relatorios.

## Guard executavel

- `I1` valida a politica e os argumentos de uma verificacao direcionada.
- `I2` exige aplicabilidade declarada para cada etapa da sprint concluida.
- `I3` exige recibo no caminho esperado, relatorio valido, SHA do PR e
  identidade do alvo local. A verificacao direcionada confere o alvo atual.
  No fechamento, o guard preserva a identidade do alvo revisado para que
  trabalhos posteriores possam alterar a mesma interface ou especificacao.

`python3 scripts/nf_gate.py integracoes` roda no gate normal, inclusive no
pre-commit e no CI. Sprints anteriores a adocao ficam fora da regra de
fechamento. Antes de implementar arquitetura ou aceitar um PR, rode a
verificacao direcionada, inclusive quando a sprint continua em andamento.
O guard verifica os arquivos e o vinculo do registro. A equipe confere se o
relatorio representa o trabalho executado e se o escopo foi classificado
corretamente.

Projetos instalados com um gate anterior precisam atualizar os scripts para
ativar a politica. Confira o guard `integracoes` em `nf_gate.py --list`.

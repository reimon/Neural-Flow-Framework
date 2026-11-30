# PRD — Neural-Flow Framework

## Identificacao

- **Versao do produto:** 0.1.0, conforme [VERSION](../../VERSION).
- **Status do documento:** aguardando revisao.
- **Data do rascunho:** 2026-11-30.
- **Responsavel nominal e ultima revisao:** pendentes (PEND-001).

## Visao geral

O Neural-Flow e um kit de governanca para equipes que desenvolvem software com
assistentes de IA. O kit organiza regras, sprints, decisoes e evidencias no repositorio.
Validadores executaveis conferem os artefatos e um painel local mostra o estado
do trabalho, os pontos que precisam de revisao e a proxima acao registrada.

A adocao comeca em um repositorio Git existente ou em um projeto novo. O kit
inclui instalador, modelos, instrucoes para agentes, validadores e um painel HTML
que abre offline. [Apresentacao do projeto](../../README.md)

## Problema e usuarios

- **Usuarios principais.** Desenvolvedores e mantenedores que usam agentes de IA
  para alterar codigo e precisam retomar o trabalho, revisar entregas e aplicar
  as mesmas regras em ferramentas diferentes.
- **Usuarios secundarios.** Revisores que conferem o escopo e as evidencias antes
  de integrar mudancas. Iniciantes podem praticar Python, testes e revisao de
  pull requests com a trilha do repositorio.
- **Problema observado.** Quando requisitos, aprovacoes e resultados de testes
  ficam dispersos em conversas, quem assume a tarefa precisa reconstruir o contexto
  e verificar por conta propria o que foi entregue.
- **Evidencia disponivel.** O manifesto descreve o problema e o guia reproduz
  uma falha que exige ajustar o nivel de supervisao para escopo sensivel.
  Entrevistas com adotantes e medidas de frequencia ainda precisam ser coletadas
  (PEND-002). [Manifesto](../Manifest-Dev-AI.md) · [Guia de instalacao](../GETTING-STARTED.md)

## Metas e objetivos

- **OBJ-001.** Permitir que outra pessoa ou agente retome a tarefa a partir do
  escopo, das decisoes e da proxima acao registrados no repositorio.
- **OBJ-002.** Tornar as regras verificaveis e oferecer uma evidencia rastreavel
  para cada reprovacao, com contexto suficiente para corrigi-la.
- **OBJ-003.** Ajudar o mantenedor a preparar a documentacao, identificar
  pendencias da sprint e comparar consumo de tokens com o orcamento registrado.

## Funcionalidades e roadmap

A coluna **Versao** descreve o que esta disponivel no checkout avaliado. A
prioridade e uma proposta para revisao. A selecao da proxima versao esta em
PEND-003.

| ID | Funcionalidade | Usuario e necessidade | Versao | Prioridade proposta | Evidencia |
| --- | --- | --- | --- | --- | --- |
| REQ-001 | Instalacao em repositorio novo ou existente | Mantenedor inicia a adocao e preserva os arquivos existentes | Atual | Essencial | [Instalador](../../scripts/nf_install.py) |
| REQ-002 | Contexto compartilhado por agentes | Equipe consulta as regras vigentes e suas fontes | Atual | Essencial | [Portas de entrada](../protocols/agent-entrypoints.md) |
| REQ-003 | Validacao executavel de artefatos | Desenvolvedor identifica desvios antes de concluir a mudanca | Atual | Essencial | [Gate](../../scripts/nf_gate.py) · [CI](../../.github/workflows/neural-flow-gates.yml) |
| REQ-004 | Relatorio de verificacao | Revisor identifica o resultado e encontra as evidencias | Atual | Essencial | [ADR-014](../adr/ADR-014-relatorio-dos-guards.md) |
| REQ-005 | Visao operacional offline | Mantenedor encontra pendencias e a proxima acao da sprint | Atual no checkout | Essencial | [Gerador do dashboard](../../scripts/nf_dashboard.py) |
| REQ-006 | Diagnostico dos documentos e prompts de criacao | Mantenedor sabe o que existe, onde esta e como criar o que falta | Atual no checkout | Essencial | [Diagnostico](../../scripts/nf_product_docs.py) · [Gerador do dashboard](../../scripts/nf_dashboard.py) |
| REQ-007 | Acompanhamento de tokens | Equipe revisa orcamento, consumo e mitigacao | Atual | Complementar | [Protocolo de tokens](../protocols/token-circuit-breaker.md) |
| REQ-008 | Laboratorio introdutorio | Iniciante pratica uma correcao, testes e revisao em um fork | Atual | Complementar | [Vagas da oficina](../../laboratorios/vagas-da-oficina/README.md) |

## Requisitos funcionais

- **REQ-001.** Instalar o kit a partir de uma copia local com Git, Bash e
  Python 3.10+. Detectar projetos novos e existentes e relatar colisoes. A
  instalacao padrao preserva o conteudo existente.
- **REQ-002.** Distribuir as instrucoes por ferramenta com referencia ao
  `AGENTS.md` e gerar um indice com fontes das regras e vigencia das decisoes.
- **REQ-003.** Rodar guards pelo terminal e oferecer verificacao no pre-commit
  habilitado e no CI configurado. Usar os arquivos em stage no hook e reportar
  a regra violada, com localizacao quando houver.
- **REQ-004.** Distinguir `conforme`, `falhou`, `sem artefato` e
  `nao executado`. Permitir salvar o relatorio JSON e consultar no painel
  inclusive os achados de uma execucao reprovada.
- **REQ-005.** Gerar o painel HTML a partir dos artefatos existentes. Mostrar
  pendencias prioritarias, sprint ativa, progresso e proxima acao registrada.
  Os atalhos levam ao achado ou ao registro relacionado.
- **REQ-006.** Diagnosticar os seis papeis documentais. Mostrar o caminho do
  arquivo encontrado e seu estado de revisao. Para um papel ausente, oferecer
  um prompt copiavel com modelo, caminho sugerido, verificacao e comando de
  regeneracao. Para candidatos ambiguos, pedir mapeamento. Aprovar somente
  com autorizacao humana explicita registrada pelo fluxo de aprovacao.
- **REQ-007.** Mostrar orcamento e consumo registrado por sprint. Exibir a
  telemetria local de Codex e Claude Code quando disponivel e distinguir a
  janela de medicao do registro declarado na sprint.
- **REQ-008.** Oferecer um exercicio Python reproduzivel, com casos de teste e
  orientacao para conferir o resultado do CI de um pull request em um fork.

## Requisitos nao funcionais

- **Operacao offline.** Os validadores principais usam a biblioteca padrao
  do Python. O HTML do painel incorpora seus estilos e scripts e pode abrir
  sem acesso a rede. Integracoes externas sao configuradas separadamente.
- **Seguranca e privacidade.** Preservar os limites de autonomia, as regras
  para aprovacoes e a protecao de segredos. A saida da telemetria usa contagens
  e metadados operacionais e omite argumentos das ferramentas.
  [Regras de seguranca](../../.github/AI_SAFETY.md) · [Coletor de tokens](../../scripts/nf_tokens.py)
- **Acessibilidade.** Permitir acesso as secoes, aos exemplos e aos prompts
  por teclado e manter os estados legiveis em telas estreitas e por texto.
- **Desempenho e disponibilidade.** O painel apresenta um retrato do momento
  da geracao. Medir tempo de geracao e definir a faixa de repositorios
  suportada pela referencia de desempenho (PEND-004).

## Experiencia do usuario

1. O mantenedor instala o kit, executa os guards e gera o painel.
2. A visao geral mostra a sprint ativa e as pendencias com atalhos para as
   evidencias. A aba **Operacao** oferece verificacoes, orcamento e historico.
3. Em **Projeto**, o mantenedor ve o estado dos documentos. Pode consultar
   um caminho existente ou copiar o prompt de um papel ausente.
4. Depois de registrar uma mudanca ou criar um documento, roda o diagnostico
   e regenera o painel para conferir o novo estado.

O detalhamento das jornadas e da interface depende dos documentos **Fluxo do
App** e **UI/UX Design** (PEND-005).

## Metricas de sucesso

| ID | Metrica | Como medir | Linha de base | Meta proposta | Periodo |
| --- | --- | --- | --- | --- | --- |
| MET-001 | Adocao inicial concluida | Proporcao de sessoes piloto que instalam o kit, rodam o gate e abrem o painel | PEND-002 | PEND-002 | Piloto, datas a definir |
| MET-002 | Tempo para localizar uma pendencia | Medir do primeiro acesso ao painel ate a abertura da evidencia correta | PEND-002 | PEND-002 | Piloto, datas a definir |
| MET-003 | Cobertura do diagnostico | Contar papeis exibidos com estado e acao coerentes em projetos de teste | Seis papeis definidos no protocolo | Seis papeis com resultado verificavel | A cada mudanca no diagnostico |
| MET-004 | Tempo de geracao do painel | Medir o comando em repositorios representativos e registrar ambiente e volume | PEND-004 | PEND-004 | Antes de definir a referencia de desempenho |

## Criterios de aceite

- **CA-001:** REQ-001 instala em um projeto descartavel novo. Em um projeto
  existente com arquivo em colisao, preserva o original na instalacao padrao.
- **CA-002:** REQ-002 gera portas de entrada e indice com fontes que podem
  ser consultadas no repositorio.
- **CA-003:** REQ-003 retorna falha em uma fixture violadora com o codigo
  esperado e aprova a fixture conforme. O hook habilitado valida o stage.
- **CA-004:** REQ-004 preserva estado e achados no JSON. O painel aceita o
  relatorio reprovado e exibe a evidencia disponivel.
- **CA-005:** REQ-005 gera HTML que abre offline. Um atalho de pendencia
  exibe a verificacao ou o registro correspondente.
- **CA-006:** REQ-006 mostra o caminho de um arquivo existente e separa
  presenca de aprovacao. Ausencia oferece um prompt. Depois de criar
  o arquivo e regenerar o painel, o papel aparece com o caminho real.
- **CA-007:** REQ-007 mostra orcamento e consumo registrado. A telemetria,
  quando disponivel, identifica o periodo medido.
- **CA-008:** REQ-008 permite reproduzir a falha inicial da decima inscricao
  e obter testes verdes com a correcao.

## Limites e fora do escopo

- O escopo principal cobre governanca do repositorio e verificacao de seus
  artefatos. Correcao de codigo, resolucao de ambiguidades e revisao semantica
  dependem da pessoa ou do assistente que conduz a tarefa.
- A interface do painel e um retrato local gerado sob demanda. Hospedagem
  gerenciada e atualizacao continua aguardam uma decisao de produto (PEND-003).
- Os requisitos desta versao cobrem instalacao, validacao, evidencias e
  diagnostico. Cobertura e custos de integracoes externas dependem de premissas
  tecnicas a registrar em TRD (PEND-005).

## Decisoes pendentes

- **PEND-001.** Os mantenedores devem indicar um responsavel nominal e revisar
  os requisitos e criterios antes de aprovar o PRD.
- **PEND-002.** Definir participantes e janela do piloto, coletar a linha de
  base e entao aprovar metas para adocao e tempo de triagem.
- **PEND-003.** Confirmar prioridades, quais mudancas locais entram na
  proxima publicacao e se hospedagem ou atualizacao continua entram no roadmap.
- **PEND-004.** Selecionar repositorios de referencia e medir tempo de geracao
  do painel antes de declarar metas e limites de escala.
- **PEND-005.** Criar e revisar TRD, Fluxo do App, UI/UX Design, Esquema
  Backend e Plano de Implementacao. Adicionar os caminhos reais e vincular
  os requisitos e criterios do PRD ao plano quando os documentos existirem.

## Referencias

- [Apresentacao e guia do projeto](../../README.md)
- [Manifesto de engenharia assistida por IA](../Manifest-Dev-AI.md)
- [Protocolo de base documental](../protocols/product-documentation.md)
- [ADR-009 — Base documental do produto](../adr/ADR-009-base-documental-do-produto.md)
- [ADR-014 — Relatorio dos guards](../adr/ADR-014-relatorio-dos-guards.md)
- [Testes do framework](../../tests/test_guards.py)

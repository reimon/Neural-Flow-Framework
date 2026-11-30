# Sprint 13 - Do codigo ao PR

## Snapshot Operacional

- App/Escopo: `Neural-Flow - laboratorio para iniciantes e guia de instalacao`
- Status: `bloqueada`
- Tipo de trabalho: `implementacao`
- Data de inicio: `2026-11-27`
- Data planejada de conclusao: `2026-11-27`
- Ultima atualizacao: `2026-11-30`
- Nivel de autonomia: `A1`
- Blocker principal: `tres participantes do piloto ainda precisam ser definidos`
- Proxima acao: `combinar tres sessoes e registrar o resultado conforme o roteiro`

## FinOps de Tokens

- Token budget: `100k`
- Consumo observado: `em andamento`
- Teto da etapa tecnica: 1.889.164 tokens faturaveis em 553 requisicoes no
  repositorio, recorte UTC de 2026-11-27 a 2026-11-30. O recorte e
  compartilhado com outras sprints. Registrar o consumo de fechamento
  apos o piloto.
- Fonte da medicao: `python3 scripts/nf_tokens.py --desde 2026-11-27 --ate 2026-11-30 --json`.
  Confianca: ALTA - contagem local executada e recorte conferido.

## Escopo incluido

- Exercicio Python, revisao em PR, CI e guia de entrada.

## Fora do escopo

- Distribuir o laboratorio pelo instalador ou publicar em nome dos alunos.

## Checklist de Acoes

- [x] 13.1 Validar as etapas local e de PR e a instalacao.
- [ ] 13.2 Observar o piloto com tres iniciantes.

## Roteiro do piloto

Convidar tres pessoas que estao aprendendo a programar. Para cada sessao,
entregar a entrada do README e iniciar a contagem de 30 minutos. Deixar
a pessoa escolher quando abrir as dicas. Registrar apenas o numero da sessao,
tempo, ultimo passo concluido, dica usada e ponto em que pediu ajuda.

- Etapa local: observar se os testes passam e pedir que a pessoa explique
  com suas palavras o que acontecia com a inscricao numero dez.
- Etapa de PR: pedir que localize o resultado do CI e aponte qual teste
  comprova a mudanca. Registrar tambem se precisou de ajuda para escolher
  o repositorio de destino.
- Criterio do piloto: pelo menos duas das tres pessoas corrigem o programa e
  explicam a falha inicial em ate 30 minutos. Revisar o primeiro ponto de
  dificuldade recorrente e repetir o teste com novos participantes.

Sessoes realizadas: 0 de 3. Aguardando participantes.

## Evidencias de Implementacao

- 2026-11-30: entrega do laboratorio e do guia conferida no commit `d508d0b` da
  main. `python3 -m unittest discover -s tests -p test_oficina_laboratorio.py`
  passou. Confianca: ALTA - historico e teste local verificados.

- 2026-11-27: PASS na instalacao offline em repositorio Git descartavel.
  O guard de sprint retornou S4 com A3 e passou apos restaurar A1.
  O instalador deixou o laboratorio fora do projeto alvo.
- 2026-11-27: PASS no ensaio das duas entradas com o comando do workflow.
  Inicio: 3 testes, exatamente 1 falha na decima inscricao. Solucao com o
  caso adicional da primeira inscricao: 4 testes passaram.
- Confianca: ALTA - execucao local dos comandos. O piloto com pessoas esta pendente.

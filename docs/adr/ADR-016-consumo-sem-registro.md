# ADR-016 - Consumo sem registro como excecao formal do B4

## Status

Aceito (Sprint 15)

## Contexto

O guard B4 reprova sprint `concluida` sem consumo de tokens registrado, e o B2
exige valor numerico. As Sprints 01, 06 e 07 entregaram o escopo, mas o consumo
do periodo nunca foi registrado. Em 2026-12-17 os transcripts locais cobriam
apenas 2026-12-17, entao os periodos dessas sprints nao podem mais ser medidos.

Sem saida formal, a sprint fica `bloqueada` para sempre ou recebe um numero
inventado. O primeiro esconde o estado real da entrega. O segundo fabrica
evidencia, o que o protocolo de Calibracao proibe. Em 2026-12-17 o usuario
escolheu a excecao formal no lugar de `cancelada` ou de manter o bloqueio.

## Decisao

`Consumo observado` aceita o valor `sem registro` quando a sprint declara
`Justificativa da ausencia de registro` com o motivo. Sem a justificativa, ou
com valor vazio como `nao se aplica`, o guard reprova: B4 na sprint `concluida`
e B2 nos demais status.

A excecao vale so para consumo que nao pode mais ser medido. Sprint com medicao
disponivel continua registrando o numero.

## Consequencias

A sprint fecha com a lacuna declarada e o motivo legivel no proprio arquivo. O
dashboard ja exibe `sem registro` para consumo nao numerico e nao muda. Nenhum
codigo de verificacao foi removido nem mudou de significado: o B4 continua
reprovando o fechamento sem registro e sem justificativa.

## Evidencia

- Data: 2026-12-17
- Sprint de origem: Sprint 15
- Guard associado: `python3 scripts/nf_gate.py budget`
- Verificacao: `test_consumo_sem_registro_justificado_fecha_sprint` e
  `test_consumo_sem_registro_sem_justificativa_reprova_b4` em `tests/test_guards.py`

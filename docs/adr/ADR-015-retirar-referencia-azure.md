# ADR-015 - Retirar a referencia Azure do Neural-Memory

## Status

Aceito (Sprint 4)

Supera ADR-001 no contrato de referencia Azure.
Supera ADR-003.

## Contexto

As Sprints 3 e 4 previam concluir a migracao da referencia Azure para Entra ID
e RBAC. Em 2026-11-30, o usuario decidiu deixar de usar a integracao e autorizou
retirar a reindexacao no GitHub. Parte da migracao tinha codigo e testes locais.
A verificacao autenticada e as operacoes sobre o state ficaram em aberto.

## Decisao

Retirar do repositorio a busca Azure, o servidor MCP de referencia, a ingestao
Azure, o hook de reindexacao e o workflow correspondente. A entrada legada
`scripts/ingest.py` informa a retirada quando chamada diretamente.

O indice local e os arquivos versionados sustentam a consulta neste
repositorio. O protocolo Neural-Memory continua opcional e independente de
backend. Ele define indexacao com metadados, busca hibrida, as interfaces MCP e
reindexacao para projetos que escolhem uma implementacao.

Os arquivos Terraform permanecem como registro operacional da infraestrutura
legada. A manutencao ou baixa de recursos Azure exige uma acao separada sob
as regras de seguranca do repositorio.

## Consequencias

O kit de adocao funciona com a stdlib e a memoria versionada. O codigo removido
pode ser consultado em uma revisao imutavel do Git. As pendencias da migracao da
referencia encerram por retirada de escopo.

## Evidencia

- Data: 2026-11-30
- Sprint de origem: Sprint 4
- Guard associado: `python3 scripts/nf_gate.py adr context agentes`
- Verificacao da retirada: `TestRetiradaReferenciaAzure` em `tests/test_guards.py`

## Referencias historicas

- `ADR-001-memoria-backend-agnostica.md` [scripts/search.py](https://github.com/reimon/Neural-Flow-Framework/blob/d508d0b66ddb24529878f59e8e8098ea906ba8a5/scripts/search.py)
- `ADR-001-memoria-backend-agnostica.md` [.github/workflows/reindex.yml](https://github.com/reimon/Neural-Flow-Framework/blob/d508d0b66ddb24529878f59e8e8098ea906ba8a5/.github/workflows/reindex.yml)
- `ADR-003-divida-admin-key-vs-rbac.md` [scripts/.env.example](https://github.com/reimon/Neural-Flow-Framework/blob/d508d0b66ddb24529878f59e8e8098ea906ba8a5/scripts/.env.example)

# Neural-Memory — Memoria institucional do Neural-Flow

## Estado atual

Consulte o indice local e os ADRs vigentes para localizar regras e decisoes.
A memoria do repositorio esta versionada no Git. Projetos adotantes podem
configurar um backend que implemente o contrato opcional Neural-Memory.

- [Indice de regras](../.neural-flow/indice-regras.md)
- [Memoria operacional e registro de solucoes](../MEMORY.md)
- [Manifesto](Manifest-Dev-AI.md)
- [Protocolo Neural-Memory](protocols/neural-memory.md)

Apos alterar uma fonte de regras, regere o indice com
`python3 scripts/nf_indice_regras.py`. Os guards validam o estado do kit com
`python3 scripts/nf_gate.py`.

## Historico da referencia Azure

A implementacao anterior usava Azure AI Search, embeddings do Azure OpenAI,
MCP para consulta e reindexacao no GitHub. Em 2026-11-30, o ADR-015 retirou
a integracao. O historico versionado preserva as decisoes e o codigo da referencia.

- [Decisao de retirada](adr/ADR-015-retirar-referencia-azure.md)
- [Memoria da referencia na revisao anterior](https://github.com/reimon/Neural-Flow-Framework/blob/d508d0b66ddb24529878f59e8e8098ea906ba8a5/docs/NEURAL-MEMORY.md)

# Bloco: 2 Investigar

> Template do framework MP-AI. Copie para `docs/blocks/` do projeto e ajuste ao cliente. O post-it do bloco está em [`fluxo-agente.excalidraw.json`](../architecture/diagrams/fluxo-agente.excalidraw.json).

**Papel:** Buscar o fato que a conduta pede, com fonte, data e autoridade.

**Entra:** Conduta que pede fato + estado.

**Sai:** Evidência no contrato de evidência.

**Nós ou módulos:**

1. Filtro de tenant vindo do estado
2. SQL ou API do cliente
3. RAG com a peça escolhida no gold set
4. Reescrever ou reordenar a busca, só se a peça exigir
5. Montar a evidência
6. Fonte insuficiente → Esclarecer ou Transferir

**Usa LLM:** Só se a peça de RAG exigir (reescrita de consulta, rerank). Prompt versionado em `prompts/investigar/`.

**Parâmetros por cliente:** Fontes e donos (mapa de dados), peça de RAG, índices, credenciais de API.

**Depende de:** Mapa de dados e mapa de cobertura do conhecimento.

**Regras:** Tenant nunca vem da fala. Documento recuperado não dá ordem.

**Erros previstos:** Fonte fora do ar → falha técnica. Conflito entre fontes → vale a de maior autoridade, com registro.

**Testes:** SEC-005, SEC-006.

**Status:** desenhado

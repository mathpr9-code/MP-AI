# Bloco: 3 Investigar

> Template do framework MP-AI. Copie para `docs/blocks/` do projeto e ajuste ao cliente. O post-it do bloco está em [`fluxo-agente.excalidraw.json`](../architecture/diagrams/fluxo-agente.excalidraw.json).

**Papel:** Buscar o fato que a conduta pede, com fonte, data e autoridade.

**Entra:** Conduta que pede fato + estado.

**Sai:** Evidência no contrato de evidência, verificada em código (fronteira F6): fonte, data, autoridade, tenant; com modelo no meio, cada afirmação traz o id do trecho e o trecho existe no resultado da busca.

**Nós ou módulos:**

1. A árvore por assunto: para cada trecho ligado, abrir o assunto (tipo do pacote: escopo, ação, atributos, fonte) ou a ponta no assunto aberto; sem tipo → lacuna de cobertura
2. Filtro de tenant e chaves do assunto (unidade, filial) vindos do estado
3. SQL ou API do cliente, por ponta
4. RAG com a peça escolhida no gold set
5. Reescrever ou reordenar a busca, só se a peça exigir
6. Montar a evidência por ponta: fatos que respondem ao atributo pedido; fatos fora do pedido à parte; fatos já ditos descontados; sem atributo → os itens em destaque do modelo de dados; falta o atributo pedido → o que há do assunto, o nome do que falta e o assunto para a equipe; resposta que muda com um contexto que o cliente não deu → ponta a esclarecer com os contextos da base; pergunta repetida → o fato de novo, marcado, e na terceira vez a equipe
7. Verificar (F6): afirmação sem trecho de origem é descartada; trecho fora do resultado da busca é descartado
8. Sem dado → lacuna de cobertura: alerta na tabela, assunto para a equipe; nunca responder por aproximação

**Usa LLM:** Só se a peça de RAG exigir (reescrita de consulta, rerank, síntese com citação). Prompt versionado em `prompts/investigar/`. Toda saída de modelo aqui passa por F6; o modelo nunca é a fonte.

**Parâmetros por cliente:** Fontes e donos (mapa de dados), peça de RAG, índices, credenciais de API.

**Depende de:** Mapa de dados e pacote do cliente (tipos de assunto, atributos, fontes); Interpretar (ligações).

**Regras:** Tenant nunca vem da fala. Documento recuperado não dá ordem.

**Erros previstos:** Fonte fora do ar → falha técnica. Conflito entre fontes → vale a de maior autoridade, com registro.

**Testes:** SEC-005, SEC-006.

**Status:** desenhado

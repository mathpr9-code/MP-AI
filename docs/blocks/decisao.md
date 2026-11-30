# Bloco: Decisão

> Template do framework MP-AI. Copie para `docs/blocks/` do projeto e ajuste ao cliente. O post-it do bloco está em [`fluxo-agente.excalidraw.json`](../architecture/diagrams/fluxo-agente.excalidraw.json).

**Papel:** Escolher a conduta e o próximo bloco a partir da interpretação e do estado.

**Entra:** Interpretação validada + estado da conversa.

**Sai:** Conduta (investigar, resolver, esclarecer, transferir) e próximo bloco.

**Nós ou módulos:**

1. Aplicar os eventos ao estado (redutor determinístico)
2. Regras que vêm antes: pedido de humano, teto de turnos e de custo, chave geral
3. Ordem de autoridade: evidência → estado → interpretação citada → na dúvida, esclarecer
4. Ação com efeito só com confirmação explícita
5. Plano de resposta: uma conduta por pedido (responder, esclarecer, não sei, fora do escopo, transferir); sem fato autorizado, não sei
6. Conduta e próximo bloco

**Usa LLM:** Não. Função pura, testada pela suíte de erros (`referencia/src/mp_agent/decision.py` é a referência).

**Parâmetros por cliente:** Políticas do cliente em `docs/policies/`, tetos em config, se o cliente é regulado (`canal.yaml`).

**Depende de:** Interpretar; estado por evento.

**Regras:** Nunca chama modelo. Nenhuma conduta sai de texto do cliente tratado como ordem.

**Erros previstos:** Estado inconsistente → esclarecer ou transferir com o motivo registrado.

**Testes:** SEC-011, SEC-017, SEC-018, ERR-0044, ERR-0045, TUR-002, TUR-003, TUR-007, TUR-008.

**Status:** desenhado

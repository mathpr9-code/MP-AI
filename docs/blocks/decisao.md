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
5. Tabela de transições: o evento proposto só muda a posição se a transição existir; senão é recusado e vira esclarecer
6. Tabela de respostas por intenção: com entrada, responder; sem entrada ou fora da lista, não sei e transferir; mesma intenção já respondida, não repetir
7. Decisão por sinais: campo de julgamento (resposta da base, assunto, fora do negócio, classificação) decide por sinal independente em três faixas de `config/faixas.yaml`; na ambígua, o caminho seguro do campo
8. Verificação do que chega (F4 e F5): só evento verificado contra mensagem, catálogo e posição entra; evento fora da tabela de transições é recusado
9. Orientação ao redator: movimento, aconteceu, precisa (dado e motivo), opções, resposta base e pendência; conteúdo, nunca frase
10. Conduta e próximo bloco

**Usa LLM:** Não. Função pura, testada pela suíte de erros (`referencia/src/mp_agent/conversa.py`, função `decidir()`, é a referência).

**Parâmetros por cliente:** Políticas do cliente em `docs/policies/`, tetos em config, se o cliente é regulado (`canal.yaml`).

**Depende de:** Interpretar; estado por evento.

**Regras:** Nunca chama modelo. Nenhuma conduta sai de texto do cliente tratado como ordem.

**Erros previstos:** Estado inconsistente → esclarecer ou transferir com o motivo registrado.

**Testes:** SEC-011, SEC-017, SEC-018, ERR-0044, ERR-0045, TUR-001, TUR-003, TUR-004, TUR-005, TUR-009, TUR-010.

**Status:** desenhado

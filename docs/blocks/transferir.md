# Bloco: 5 Transferir e fechar

> Template do framework MP-AI. Copie para `docs/blocks/` do projeto e ajuste ao cliente. O post-it do bloco está em [`fluxo-agente.excalidraw.json`](../architecture/diagrams/fluxo-agente.excalidraw.json).

**Papel:** Passar para uma pessoa ou encerrar a conversa, sem beco sem saída.

**Entra:** Gatilho de transferência ou fim.

**Sai:** Conversa entregue à fila da DeskRio ou fechada.

**Nós ou módulos:**

1. Gatilho: pedido, risco, fonte insuficiente, teto
2. Calcular `janela_expira_em` e `proximo_atendimento_humano` (calendário)
3. Resumo do handoff
4. Pacote de handoff com idempotência → fila ou setor na DeskRio
5. Janela fecha antes do retorno → agendar o template de retomada
6. Encerrar: uma retomada por inatividade; a última mensagem diz como voltar

**Usa LLM:** Sim, só para o resumo do handoff.

**Parâmetros por cliente:** Setores e filas, calendário, template de retomada aprovado, se o cliente é regulado, conexão (API oficial ou espelhamento).

**Depende de:** `canal.yaml`, `calendario.yaml`; referência em `referencia/src/mp_agent/channel.py`.

**Regras:** Pedido de humano atendido em qualquer ponto, sem exigir motivo. Cliente regulado: humano das 8h às 20h, sete dias. Nunca informa sucesso antes de registrar a transferência.

**Erros previstos:** Fila sem aceite no prazo → alerta. Falha de envio → nova tentativa com a mesma chave de idempotência.

**Testes:** SEC-002, SEC-017, SEC-019.

**Status:** desenhado

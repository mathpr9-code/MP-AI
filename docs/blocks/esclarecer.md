# Bloco: 5 Esclarecer

> Template do framework MP-AI. Copie para `docs/blocks/` do projeto e ajuste ao cliente. O post-it do bloco está em [`fluxo-agente.excalidraw.json`](../architecture/diagrams/fluxo-agente.excalidraw.json).

**Papel:** Fazer a pergunta mínima que destrava o turno.

**Entra:** Conduta de lacuna + estado.

**Sai:** Pergunta aberta registrada no estado.

**Nós ou módulos:**

1. Achar a lacuna: ponta a esclarecer (a resposta muda com o contexto do pedido ou com o dono do fato, e o cliente não disse qual; as opções são as que a base tem, uma pergunta por vez), campo a coletar, trecho sem âncora, resposta que não encaixou na expectativa
2. Contar as tentativas; no limite, transferir
3. Pergunta mínima, do catálogo de perguntas, no tom da conversa; uma por mensagem
4. Gravar a expectativa (tipo, assunto, respostas admitidas e efeito de cada uma) antes do envio

**Usa LLM:** Sim, só para formular a pergunta. O que perguntar é decidido pelo código.

**Parâmetros por cliente:** Catálogo de perguntas, limite de tentativas, opções por ocasião, parsers por campo.

**Depende de:** Decisão.

**Regras:** Uma pergunta por vez. Toda pergunta fica gravada, para a resposta curta ser lida contra ela.

**Erros previstos:** Segunda falha no mesmo campo → transferir.

**Testes:** SEC-001, SEC-003, SEC-011, ERR-0045.

**Status:** desenhado

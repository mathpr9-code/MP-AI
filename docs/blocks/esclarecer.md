# Bloco: 4 Esclarecer

> Template do framework MP-AI. Copie para `docs/blocks/` do projeto e ajuste ao cliente. O post-it do bloco está em [`fluxo-agente.excalidraw.json`](../architecture/diagrams/fluxo-agente.excalidraw.json).

**Papel:** Fazer a pergunta mínima que destrava o turno.

**Entra:** Conduta de lacuna + estado.

**Sai:** Pergunta aberta registrada no estado.

**Nós ou módulos:**

1. Achar a lacuna
2. Contar as tentativas; no limite, transferir
3. Pergunta mínima, no tom da conversa
4. Gravar a pergunta aberta (OpenQuestion)

**Usa LLM:** Sim, só para formular a pergunta. O que perguntar é decidido pelo código.

**Parâmetros por cliente:** Limite de tentativas, opções por campo.

**Depende de:** Decisão.

**Regras:** Uma pergunta por vez. Toda pergunta fica gravada, para a resposta curta ser lida contra ela.

**Erros previstos:** Segunda falha no mesmo campo → transferir.

**Testes:** SEC-001, SEC-003, SEC-011, ERR-0045.

**Status:** desenhado

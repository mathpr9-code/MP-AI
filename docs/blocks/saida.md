# Bloco: Saída

> Template do framework MP-AI. Copie para `docs/blocks/` do projeto e ajuste ao cliente. O post-it do bloco está em [`fluxo-agente.excalidraw.json`](../architecture/diagrams/fluxo-agente.excalidraw.json).

**Papel:** Entregar a resposta e fechar o turno.

**Entra:** Texto aprovado, pergunta ou aviso de transferência.

**Sai:** Mensagem no canal; estado e registro do turno gravados.

**Nós ou módulos:**

1. Sinal de "digitando" desde o fim do buffer
2. Dividir em bolhas
3. Enviar pela DeskRio (outbox, nova tentativa)
4. Gravar a fala do agente com a pergunta aberta
5. Registro do turno (replay) e trace por etapa
6. Liberar a trava (hoje só pelo TTL; falta no Fluxo padrão)

**Usa LLM:** Não.

**Parâmetros por cliente:** Tamanho de bolha, intervalo entre bolhas, credencial DeskRio.

**Depende de:** Resolver, Esclarecer ou Transferir.

**Regras:** Nada é enviado sem passar pelo verificador. Conteúdo de conversa no trace segue o prazo de retenção.

**Erros previstos:** Envio falhou → outbox tenta de novo; depois, falha técnica.

**Testes:** Orçamento de latência no trace; suíte de erros.

**Status:** desenhado

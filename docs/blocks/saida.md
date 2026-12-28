# Bloco: Saída

> Template do framework MP-AI. Copie para `docs/blocks/` do projeto e ajuste ao cliente. O post-it do bloco está em [`fluxo-agente.excalidraw.json`](../architecture/diagrams/fluxo-agente.excalidraw.json).

**Papel:** Entregar a resposta e fechar o turno.

**Entra:** Texto aprovado, pergunta ou aviso de transferência.

**Sai:** Mensagem no canal; estado e registro do turno gravados.

**Nós ou módulos:**

1. Sinal de "digitando" desde o fim do buffer
2. Dividir em bolhas
3. Antes de enviar: chegou mensagem nova do cliente ou um humano assumiu? Se sim, refazer o turno ou descartar
4. Enviar pela DeskRio (outbox, nova tentativa)
5. Gravar a fala enviada com a expectativa (de qualquer autor: agente, pessoa, proativa, sistema)
6. Registro do turno (replay) e trace por etapa
7. Liberar a trava (hoje só pelo TTL; falta no Fluxo padrão)

**Usa LLM:** Não.

**Parâmetros por cliente:** Tamanho de bolha, intervalo entre bolhas, credencial DeskRio.

**Depende de:** Resolver, Esclarecer ou Transferir.

**Regras:** Nada é enviado sem passar pelo verificador (F8) e pela checagem de turno obsoleto e humano (F9). Conteúdo de conversa no trace segue o prazo de retenção.

**Erros previstos:** Envio falhou → outbox tenta de novo; depois, falha técnica.

**Testes:** TUR-007, TUR-008; orçamento de latência no trace; suíte de erros.

**Status:** desenhado

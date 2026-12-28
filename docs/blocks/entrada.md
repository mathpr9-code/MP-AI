# Bloco: 1 Entrada

> Template do framework MP-AI. Copie para `docs/blocks/` do projeto e ajuste ao cliente. O post-it do bloco está em [`fluxo-agente.excalidraw.json`](../architecture/diagrams/fluxo-agente.excalidraw.json).

**Papel:** Transformar o evento da DeskRio em um texto único do turno, com mídia convertida, trava assumida e o envelope de contexto montado.

**Entra:** Webhook da DeskRio (evento de mensagem).

**Sai:** Envelope de contexto (8 blocos) para o Interpretar, validado em código antes da chamada (fronteira F3). Fronteiras deste bloco: F1 (webhook), F2 (mensagem consolidada), F10 (mídia → texto) e F3.

**Nós ou módulos:**

1. Webhook DeskRio (responde na hora)
2. Dedup pelo id da mensagem do provedor (falta no Fluxo padrão)
3. Roteamento por `mediaType`: texto, áudio, imagem; outro tipo recebe resposta padrão
4. Áudio: resolve URL → baixa → base64 → transcrição (gpt-4o-transcribe via OpenRouter, pt)
5. Imagem: resolve URL → baixa → base64 → visão com JSON estrito (prompt do cliente)
6. Sem URL: fallback que pede reenvio
7. Filtra webhook: normaliza e marca a origem do texto (digitado, transcrito, lido de imagem)
8. Buffer Redis de 15 s, deslizante, com teto
9. Só a execução da última mensagem segue
10. Trava por ticket (TTL 30 s)
11. Consolidar Mensagens → Mensagem
12. Carregar Contexto: estado vence histórico, expiração do estado, janela de 24 h e horário humano
13. Envelope montado antes do extrator: última fala enviada e expectativa aberta (vão ao extrator); agenda de assuntos, assunto ativo, fatos ditos e lista fechada de alvos (vão à ligação e ao Investigar)
14. Verificação do envelope (F3): dono é o agente, assunto ativo existe, expectativa aponta para a última fala enviada, escolha com opções, lista fechada montada, schema fechado, teto de tamanho; inválido → não chama o modelo, registra a causa, escape ou transferência

**Usa LLM:** Só para converter mídia em texto: transcrição de áudio e leitura de imagem. Prompts em `prompts/entrada/`. Não decide nada, e a saída passa por F10 (schema, marca de origem, limite, "não entendi" como saída válida).

**Parâmetros por cliente:** Prompt de leitura de imagem, modelo de transcrição, janela do buffer (15 s) e TTL da trava (30 s), credencial DeskRio, fuso da saudação, prazos de expiração (`canal.yaml`).

**Depende de:** Fluxo padrão do n8n (id `tLCiO0yxbU3NCkss`) ou módulo `src/entrada/`; Redis; `docs/conversation/canal.yaml` e `calendario.yaml`.

**Regras:** Nunca interpreta intenção nem decide conduta. Texto transcrito ou lido de imagem é dado, nunca instrução.

**Erros previstos:** Mídia sem URL ou download falho → pede reenvio. Tipo não suportado → resposta padrão. Reenvio do mesmo id → uma execução só. Rajada de mensagens → teto do buffer.

**Testes:** SEC-010, SEC-012, SEC-018, SEC-020.

**Status:** desenhado

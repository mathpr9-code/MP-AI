# Esclarecer: vale quando o contexto muda a resposta, e como validador do Investigar

**Data:** 30/12/2026
**Quem decidiu:** Matheus Pereira Ribeiro
**Vale para:** o Esclarecer e o Investigar, em agente de IA e em chatbot.

## Decisão

1. O Esclarecer continua no núcleo. Ele passa a valer quando a resposta muda conforme um contexto que o cliente não
   deu (exemplo: o preço da limpeza é um para adulto e outro para infantil, e o cliente não disse qual).
2. Fora desse caso, o Esclarecer pode servir como validador do Investigar: um esclarecimento de fato, quando o
   Investigar precisa confirmar o que foi pedido antes de responder.
3. As opções de uma pergunta de esclarecimento vêm sempre do que a base tem; opção sem dado não é oferecida
   (decisão `2026-12-30-investigar-responde-com-o-que-tem.md`).
4. Os três pontos do passo ref-06 que ainda não estão como no exemplo do Matheus entram na Fase 4: a regra do
   redator para a segunda explicação (explicar de outro jeito e perguntar se ficou dúvida), a fala da terceira
   repetição e o resumo do assunto como fato cadastrado e em destaque.

## Por quê

Com o pedido amplo respondido direto, a pergunta de escolha ficou sem gatilho. Perguntar só ajuda quando a resposta
depende do que o cliente ainda não disse; nos outros casos a IA responde com o que tem.

## O que muda

- Referência: passo novo para o gatilho do item 1, com caso na suíte de erros escrito antes; espera o `autorizo`.
- O alcance do item 2 (quando o Investigar pede a confirmação) é definido com o Matheus antes de virar código.
- Texto do Esclarecer no `docs/FRAMEWORK.md` e no Notion: Fase 4.

# Investigar: o que eu tenho sobre este assunto, cruzado com o que foi pedido

**Data:** 30/12/2026
**Quem decidiu:** Matheus Pereira Ribeiro
**Vale para:** o Investigar, o Resolver e o Esclarecer, em agente de IA e em chatbot.

## Decisão

1. O Investigar pergunta ao banco o que existe sobre o assunto e cruza com o que o cliente pediu. Não pergunta só se
   o dado pedido existe.
2. **Resposta parcial.** Quando existe parte do que foi pedido, a IA responde com o que tem, diz o que não tem e
   transfere por causa do que falta. Vale por assunto, como já vale entre assuntos: o que é do escopo é respondido,
   o que não é vai para a equipe, e a IA pergunta se pode transferir ou se há mais algo a tratar.
3. **Pedido amplo vira resposta.** "Me fala do clareamento" é respondido com o que o banco tem do assunto. A IA não
   devolve uma lista de opções perguntando o que o cliente quer saber; opção sem dado nunca é oferecida.
4. **Assunto com muita informação.** A resposta se baseia no que foi perguntado: um resumo do assunto e os itens
   principais em tópicos, não tudo o que existe. O resto sai quando o cliente pergunta.
5. **Tudo o que a IA diz está no banco.** Condição de pagamento, quem avalia, próximo passo oferecido: sem cadastro,
   não é dito. O que não está no banco é pendência: vira observação de atenção no Langfuse, para o dado ser buscado.
6. **Pergunta repetida.** Se o cliente repete a pergunta, provavelmente não entendeu a primeira explicação: a IA
   responde de novo, de outro jeito, e pergunta de forma cordial se ficou alguma dúvida. Não é lacuna de dado.

## Por quê

O modelo de dados em árvore (dono, o que fica debaixo dele, um fato em um lugar) existe para o Investigar saber onde
está cada coisa e responder com clareza. A referência ficou aquém disso em dois pontos: o pedido amplo virava
pergunta, e a falta de um atributo, depois da correção ref-04, virava só transferência, sem dizer o que havia.

## O que muda

- Referência: passo novo, com casos na suíte de erros escritos antes; o esperado do ERR-0047 muda para "responde o
  que tem e transfere".
- Texto do Investigar, do Resolver e do Esclarecer no `docs/FRAMEWORK.md` e no Notion: na Fase 4 do plano
  `docs/plans/2026-12-30-base-documentada-dados-auditoria-e-arvore.md`.
- Em aberto, para o Matheus: o que fazer na terceira repetição da mesma pergunta; aviso imediato quando um fluxo cai
  em dado ausente.

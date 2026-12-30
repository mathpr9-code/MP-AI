# Itens principais, terceira repetição e aviso de dado ausente

**Data:** 30/12/2026
**Quem decidiu:** Matheus Pereira Ribeiro
**Complementa:** `docs/decisoes/2026-12-30-investigar-responde-com-o-que-tem.md`, fechando os dois pontos que ela
deixou em aberto.

## Decisão

1. **Itens principais são definidos com o cliente.** Quando o cliente tem um assunto com muitos itens, a Etapa 0
   leva a ele uma lista (planilha ou página) e pergunta quais itens ele quer que a IA informe primeiro; pode haver
   variação definida com ele. Caso simples, o Matheus define. É ponto de atenção da modelagem de dados e do passo da
   Etapa 0, e fica gravado no modelo de dados, não no prompt.
2. **Terceira repetição da mesma pergunta transfere para a equipe.** Na segunda vez a IA explica de outro jeito e
   pergunta se ficou dúvida; na terceira, transfere.
3. **Aviso de dado ausente.** Quando um fluxo cai em dado ausente, a ocorrência é gravada num esquema organizado
   por cliente, com o identificador do trace e da sessão do Langfuse, para a observabilidade ficar ligada ao
   registro. Um fluxo no n8n faz o aviso; a ferramenta que o Matheus já usa para o mapa diário dos fluxos lê esses
   registros.

## Por quê

O código não tem como saber quais itens são os principais de um negócio: é escolha do cliente. Duas explicações sem
resultado indicam que a IA não resolve aquela dúvida. Dado ausente que ninguém vê continua ausente.

## O que muda

- Itens 1 e 2: entram no passo da referência que executa a decisão do Investigar; o texto, na Fase 4.
- Item 3: frente própria, com plano em `docs/plans/` depois da Fase 4; nada é construído por esta decisão.

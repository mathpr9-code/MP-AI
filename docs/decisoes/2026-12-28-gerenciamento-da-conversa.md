# Gerenciamento da conversa: assuntos, ligação conferida e transições com guarda

- **Data:** 28/12/2026
- **Quem decidiu:** Matheus Pereira Ribeiro
- **O que foi decidido:** o framework passa a gerenciar a conversa por assuntos, sobre as seis etapas que já existem
  (Entrada, Interpretar, Investigar, Resolver, Esclarecer, Transferir). Vale para qualquer agente; nenhum cliente é o
  padrão.
  1. **Assuntos.** Cada coisa que o cliente quer é um assunto, com situação, pontas e posição próprias. A conversa
     guarda o assunto ativo; só um fica ativo por vez, e os demais esperam.
  2. **Interpretar em dois passos.** Traduzir: o extrator continua só passando a fala para código, agora em trechos
     literais, sem ver o estado. Ligar: o código liga cada trecho à expectativa aberta, a um assunto aberto ou a um
     tipo de assunto quando há âncora literal (termo do catálogo, opção oferecida, dado de parser); o modelo só é
     chamado para os trechos que sobraram e escolhe numa lista fechada montada pelo código naquele turno.
  3. **Investigar como árvore por assunto.** Para cada assunto, em código: é do escopo; não sendo, há o que fazer com
     ele; que informações existem; quais respondem ao que foi perguntado; o que já foi dito; o que falta. Cada ponta é
     marcada com a evidência que a fechou.
  4. **Regra de corte.** Ligação sem âncora literal e sem forma já conferida é marca não conferida: nunca fecha
     assunto, transfere nem executa sozinha. O agente diz o que entendeu ou pergunta, e a forma vai para a tabela de
     alertas.
  5. **Expectativa e catálogo de perguntas.** Toda mensagem que sai para o cliente, de qualquer autor, grava o envio
     e, se pergunta ou anuncia algo, a expectativa com as respostas que admite, antes de enviar. Toda pergunta sai de
     um catálogo em que respostas opostas não levam à mesma saída.
  6. **Transições com guarda.** Fechar assunto, seguir para o próximo, anunciar a equipe, transferir e encerrar só
     acontecem com a condição conferida no estado.
  7. **Lacuna de cobertura.** Assunto do negócio sem tipo, sem ação ou sem dado vira linha na tabela de alertas e
     assunto para a equipe; um agente diário agrupa e propõe, e uma pessoa aprova. Não se confunde com a "lacuna" do
     Esclarecer, que é informação que falta pedir ao cliente.
  8. **Decisão por sinais continua.** Âncora literal é a faixa alta; a faixa do meio é a marca não conferida. O
     princípio de verificar toda saída de modelo em código não muda.
  9. **Fronteiras não são renumeradas.** A conferência da ligação é a F4b.
  10. **A tabela de respostas por intenção é absorvida pelo pacote do cliente** (tipos de assunto, atributos, fontes,
      catálogo de perguntas, política de transferência, persona).
  11. **Ordem.** O núcleo de referência roda e passa nos casos, sem modelo, antes de o texto normativo ser reescrito.
      Nenhum agente em produção muda antes da medição e do replay.

  Vocabulário fixado: trecho, assunto, tipo de assunto, ponta, expectativa (generaliza "pergunta aberta"), ligação
  (conferida ou não conferida), lacuna de cobertura, pacote do cliente, catálogo de perguntas.

  Nas palavras dele: "o investigar ele tem que ter essa árvore bem definida e abrir isso, essa árvore por assunto. E
  ir marcando"; "toda LLM tem que ter uma verificação de saída. Assim como o que chega na máquina também deve ser
  verificado."
- **Por quê:** o framework já diz que o turno é um par e que a posição é do código, mas guarda uma posição e uma
  pergunta aberta por conversa e uma intenção por mensagem. Mensagem com mais de um pedido perde um deles, resposta
  curta é lida solta, a transferência sai no meio e não há como abrir a conversa e ver o que foi enviado, o que
  voltou e como foi lido. A base: registro só de acréscimo (Fowler, Event Sourcing); turno como função de estado e
  evento e fluxo de controle no código (12-Factor Agents, fatores 8 e 12); contexto montado pelo código (Anthropic,
  context engineering); modelo que só emite comandos sobre itens existentes (Rasa CALM); árvore de atividades e
  anexação por código (Lemon et al., 2002); registro por objetivo com situação (ATOD); pilha de perguntas em aberto
  (GoDiS/TrindiKit; RavenClaw).
- **O que muda:** nada ainda no texto do framework. O plano está em
  `docs/plans/2026-12-28-gerenciamento-da-conversa.md`: primeiro a referência em código, depois `docs/FRAMEWORK.md` e
  o Notion, no mesmo dia, por blocos.
- **Fontes (consultadas em 27 e 28/12/2026):**
  https://martinfowler.com/eaaDev/EventSourcing.html ·
  https://github.com/humanlayer/12-factor-agents ·
  https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents ·
  https://rasa.com/docs/learn/concepts/dialogue-understanding/ ·
  https://aclanthology.org/W02-0216/ ·
  https://arxiv.org/abs/2601.11854 ·
  https://people.ict.usc.edu/~traum/Papers/is2000.pdf ·
  https://www.isca-archive.org/eurospeech_2003/bohus03_eurospeech.pdf

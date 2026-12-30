> Parte do [framework MP-AI](../../README.md). Gerada de [`docs/FRAMEWORK.md`](../FRAMEWORK.md), o documento único: edite lá, não aqui.

# 1. Entrada — do webhook ao Interpretar

Boa parte dos erros atribuídos ao extrator nasce antes dele: mensagem picada, áudio não transcrito, estado não carregado, última fala do agente ausente. A entrada é orquestrada por código e é igual para qualquer agente. O LLM entra aqui só para converter mídia em texto (transcrever áudio, descrever ou ler imagem) e não decide nada: o texto derivado segue marcado com a origem, como dado; o que muda por cliente são as peças de mídia e de buffer.

## Os seis passos da entrada

| Passo | O que faz | Por quê | O que direciona a escolha |
| --- | --- | --- | --- |
| 1. Receber | Valida a origem do webhook, grava a mensagem bruta e confirma o recebimento na hora | O provedor reenvia quando não recebe confirmação rápida; processar dentro do webhook gera duplicata | Sempre igual |
| 2. Deduplicar | Descarta mensagem com id já visto | Reenvio do provedor não pode virar segunda resposta | Sempre igual |
| 3. Normalizar por tipo | Converte tudo em texto: áudio transcrito, imagem descrita ou lida, documento extraído | O extrator trabalha com texto; sem isso, mídia vira mensagem vazia | Quais tipos o público do cliente realmente envia |
| 4. Buffer | Junta as mensagens enviadas em sequência em um turno só | A pessoa escreve em três mensagens o que é uma frase; sem buffer são três execuções e respostas atravessadas | Canal e hábito do público |
| 5. Trava por conversa | Garante uma execução por conversa por vez | Duas execuções simultâneas leem o mesmo estado e gravam por cima uma da outra | Sempre igual; muda só a tecnologia |
| 6. Carregar e montar | Lê histórico, estado, pendência aberta e a última fala do agente, e monta o envelope de contexto | Sem isso o extrator lê a mensagem solta | Sempre igual |

## Peças de mídia

| Peça | O que faz | Para que serve | Quando não usar |
| --- | --- | --- | --- |
| M1 — Só texto | Mídia recebe resposta padrão pedindo texto | Primeira versão, público que só escreve | Público que manda áudio com frequência |
| M2 — Áudio transcrito | Transcreve e segue como texto | Público que fala em vez de digitar | Quando o custo por minuto não cabe no orçamento |
| M3 — Imagem | Modelo de visão descreve ou lê o conteúdo | Comprovante, foto de produto, print de erro | Quando a imagem exige decisão que só humano pode tomar |
| M4 — Documento | Extrai o texto do arquivo | PDF de pedido, exame, contrato | Documento sensível sem política de tratamento |

Regras para qualquer peça de mídia: guardar o original e o texto derivado; marcar a origem do texto (digitado, transcrito, lido de imagem), porque transcrição erra e o extrator precisa saber; definir a resposta para tipo não suportado (figurinha, localização, contato), em vez de ignorar.

## Peças de buffer

| Peça | Como funciona | Para que serve | Custo |
| --- | --- | --- | --- |
| B1 — Sem buffer | Cada mensagem é um turno | Canal em que a pessoa manda uma mensagem por vez | Respostas atravessadas em canal de mensagem |
| B2 — Janela fixa | Espera um tempo fixo depois da primeira mensagem | Simples de implementar | Corta quem digita devagar; atrasa quem manda uma só |
| B3 — Janela deslizante | O tempo recomeça a cada mensagem nova, com um teto máximo | Padrão para WhatsApp | Precisa de armazenamento rápido com expiração e de teto |
| B4 — Adaptativo | Janela curta se a mensagem parece completa, longa se parece cortada | Reduz latência sem perder mensagem picada | Regra a mais para testar e manter |

Parâmetros que entram no quadro: duração da janela, teto máximo de espera e o que fazer quando chega mensagem nova durante o processamento (entra no próximo turno, ou cancela a resposta em andamento). Os valores são calibrados por cliente; não há número universal.

Os fluxos atuais em n8n já têm nós de tratamento de texto, áudio e imagem e de buffer. Eles são a referência de implementação dessas peças e estão documentados nó a nó em "Desenho do fluxo — passo 0.7b".

## O turno é um par: fala do agente mais resposta do cliente

Uma resposta curta só tem significado junto com a pergunta que a provocou. O erro mais comum de interpretação é ler "sim", "não", "ok" ou "a segunda" soltos.

Exemplo do erro: o agente pergunta "Posso ajudar com mais alguma coisa?", o cliente responde "sim", e o fluxo transfere para humano. O "sim" foi lido como gatilho porque a pergunta do agente não estava no contexto do extrator e nenhuma regra ligava a resposta à pergunta.

A correção é estrutural, em cinco regras:

1. **Toda mensagem que sai para o cliente é gravada com o que ela abriu.** Do agente, de uma pessoa, proativa ou do sistema: quando a fala pergunta ou anuncia algo, o código grava a **expectativa**: o tipo de pergunta (do catálogo), o assunto, as respostas que admite e o que cada uma causa. Quem grava é o código, que conhece o movimento que mandou redigir, não o modelo. Nenhum envio fora desse caminho.
2. **O extrator sempre recebe a última fala enviada e a expectativa aberta, só para ler.** Ele devolve trechos literais com o tipo de fala; não diz a que a mensagem responde. Quem liga cada trecho à expectativa é a **ligação**, em código (ver "2 Interpretar — Ligar").
3. **O código resolve a resposta contra a expectativa, só com ligação conferida.** Forma já conferida para aquele tipo de pergunta, opção oferecida ou valor do parser produzem o efeito que a expectativa gravou, e só esse. A mesma palavra tem efeitos diferentes em perguntas diferentes.
4. **Resposta curta sem expectativa aberta nunca dispara ação.** Fica gravada, sem efeito; não vira pergunta nem fecho.
5. **Gatilho semântico exige ato explícito com evidência literal.** Transferir por pedido do cliente precisa do ato `pede_humano` ancorado em um termo do pacote, como "quero falar com atendente". Polaridade solta não é gatilho; marca não conferida nunca fecha, transfere nem executa.

O que o código grava junto com a fala do agente:

```json
{
  "turno": "t7",
  "autor": "agente",
  "texto": "<fecho leve ligado ao que o cliente buscava>",
  "movimento": "check",
  "expectativa": {
    "id": "E7",
    "tipo": "check_de_fechamento",
    "assunto": "A1",
    "respostas": {"nada_mais": "fechar_assunto", "faltou_algo": "perguntar_o_que_faltou"},
    "expira_em_turnos": 2
  }
}
```

O que o extrator devolve para a resposta "só isso, obrigado" (traduzir):

```json
{"trechos": [{"id": "i1", "texto": "só isso", "ato": "confirmacao", "mencoes": []},
             {"id": "i2", "texto": "obrigado", "ato": "agradecimento", "mencoes": []}]}
```

O que a ligação (código) grava: `i1 → E7, resposta nada_mais, âncora "forma: só isso"` e `i2 → nenhum`. O código aplica `fechar_assunto` em A1 e ativa o próximo assunto, se houver; sem assunto para a equipe, encerra. Nenhum caminho leva a Transferir. Se o cliente tivesse escrito uma forma ainda não conferida ("tamo junto"), a ligação ficaria como marca não conferida: o agente diz o que entendeu e a expectativa continua aberta.

Daí a regra do catálogo: "Posso ajudar com mais alguma coisa?" admite "sim" nas duas leituras (quer mais, ou confirma que acabou) e por isso não entra no catálogo de perguntas. Toda pergunta do catálogo tem respostas opostas levando a saídas diferentes.

| O agente disse | O cliente respondeu | Leitura solta, errada | Leitura como par, certa |
| --- | --- | --- | --- |
| "Posso ajudar com mais alguma coisa?" | "sim" | Pedido de humano | Quer continuar; perguntar o quê |
| "Quer que eu te passe para um atendente?" | "sim" | Confirmação genérica | Aceitou a transferência oferecida |
| "Confirma o agendamento para sábado às 10h?" | "não" | Encerrar | Recusou a confirmação; perguntar o que mudar |
| Apresentou duas opções | "a segunda" | Mensagem sem sentido | Escolheu a opção 2 |
| Nenhuma expectativa aberta | "ok" | Confirmação de alguma ação | Recebimento; não dispara nada |
| Perguntou a data | "quanto custa?" | Data inválida | Mudou de assunto; a pendência da data continua aberta |

## Como o estado volta para o Interpretar

```txt
resposta decidida
   ↓
grava evento: fala do agente + movimento + expectativa
   ↓
envia pelo canal (outbox)
   ↓
... cliente responde ...
   ↓
ENTRADA: recebe, deduplica, normaliza, buffer, trava
   ↓
carrega: assuntos e situações + assunto ativo + expectativa aberta + última fala enviada + fatos já ditos
   ↓
INTERPRETAR, traduzir: trechos literais, sem ver o estado
   ↓
INTERPRETAR, ligar: cada trecho → expectativa, assunto aberto, tipo de assunto ou nenhum (código primeiro)
   ↓
INVESTIGAR: aplica o efeito da expectativa respondida; abre e atualiza a árvore por assunto
   ↓
DECISÃO: um assunto ativo; grava a expectativa nova antes de enviar
```

O histórico que o extrator recebe traz sempre autor e ordem. Sem isso ele não distingue o que a IA disse do que o cliente disse.

Casos que toda suíte de erros tem desde o primeiro dia: "sim" depois de pergunta de encerramento; "sim" depois de oferta de transferência; "não" depois de pedido de confirmação; "ok" sem pergunta aberta; "a segunda" depois de opções; mudança de assunto com expectativa aberta; resposta a uma pergunta de dois turnos atrás; dois ou mais pedidos na mesma mensagem; dúvida no meio do assunto ativo; "ok" depois do check de fechamento e "ok" depois do anúncio de transferência (efeitos diferentes); forma não conferida (marca não conferida não fecha).

## Carregar Contexto — contrato do componente

O passo 6 da entrada é um componente próprio, com contrato e testes. É código, não LLM, e é determinístico: o mesmo estado produz o mesmo envelope. Boa parte dos erros atribuídos ao extrator é erro de contexto: a pendência não estava lá, o termo do cliente não estava lá, a data de referência não estava lá.

O envelope tem blocos fixos, nesta ordem:

| # | Bloco | Conteúdo | De onde vem | Regra |
| --- | --- | --- | --- | --- |
| 1 | Última fala enviada e expectativa aberta | O texto que saiu por último (de qualquer autor), a expectativa aberta com o tipo de pergunta e as respostas que admite | Registro gravado no envio | Sempre presente; quando não há expectativa, o bloco diz "nenhuma". Só isto vai ao extrator como contexto de leitura |
| 2 | Agenda de assuntos e lista fechada de alvos | O assunto ativo, os assuntos abertos com situação e pontas abertas, os fatos já ditos por assunto, e a lista fechada que a ligação pode apontar (a expectativa, os assuntos abertos, os tipos de assunto do pacote) | Snapshot do estado; pacote do cliente | Só o que o código validou. Não vai ao extrator (ele traduz sem ver o estado); vai à ligação e ao Investigar |
| 3 | Histórico recente | Por padrão, só a última fala do agente (já no bloco 1); turnos a mais só se a medição no gold set mostrar ganho | Histórico bruto | Janela mínima; o histórico contamina a leitura da mensagem atual (ver Fronteiras de verificação) |
| 4 | Resumo do que saiu da janela | Resumo estruturado, com ids dos turnos de origem | Gerado fora do turno | É índice; não substitui o original |
| 5 | Perfil de domínio do cliente | Termos, sinônimos, apelidos de produtos e serviços | `CONTEXT.md` versionado | Só os termos ligados aos tipos de assunto do pacote |
| 6 | Contexto operacional | Data e hora local, dia da semana, aberto ou fechado, próximo atendimento humano | Código e calendário operacional | O modelo nunca calcula data nem horário. "Amanhã" é resolvido pelo código a partir da data de referência |
| 7 | Schema da tradução | Atos e tipos de menção que o extrator pode devolver | Código | Lista fechada, com `outro`; o mesmo schema em todas as posições, porque o extrator não vê o estado |
| 8 | Cobertura | O que ficou de fora e por quê | Código | O extrator sabe quando o contexto está incompleto |

```json
{
  "ultima_fala": {"turno": "t7", "autor": "agente", "texto": "Posso confirmar sábado de manhã?"},
  "expectativa": {"id": "E7", "tipo": "confirmacao_acao", "assunto": "A1", "respostas": ["aceitou", "recusou"]},
  "agenda": {"ativo": "A1",
             "assuntos": [{"id": "A1", "tipo": "agendar", "situacao": "aguardando_cliente",
                           "campos": {"servico": "limpeza", "data": "sábado", "periodo": "manhã"}, "fatos_ditos": []}]},
  "alvos": ["E7", "A1", "agendar", "cancelar", "preco_limpeza", "convenio"],
  "dominio": {"limpeza": ["profilaxia", "limpar os dentes"]},
  "operacional": {"agora": "2026-11-26T15:40-03:00", "aberto": true, "proximo_atendimento": null},
  "schema": {"atos": ["pedido", "pergunta", "informacao", "confirmacao", "negacao", "correcao", "agradecimento", "despedida", "pede_humano", "outro"],
             "mencoes": ["servico", "data", "hora", "periodo", "quantidade", "pessoa"]},
  "cobertura": {"turnos_omitidos": 0}
}
```

Dois destinos: o extrator recebe os blocos 1, 5, 6, 7 e 8 (mensagem, última fala, domínio, operacional, schema, cobertura); a ligação e o Investigar recebem também o bloco 2. O extrator não vê a agenda nem a lista de alvos.

Regras do componente:

1. **Contexto justo, não contexto máximo.** A atenção do modelo é um orçamento: quanto mais tokens no contexto, pior ele recupera o que importa. Cada bloco entra porque o eval mostrou que ajuda.
2. **Estado vence histórico.** Em conversa de vários turnos, os modelos assumem coisas cedo, se apoiam nessas suposições e não se recuperam; o estudo de Laban et al. mediu queda média de 39% do turno único para o multi-turno. Por isso o estado confirmado pelo código vai em estrutura, a cada turno, para a ligação e o Investigar; o extrator lê só a mensagem atual e a última fala, não a própria memória acumulada.
3. **O envelope é gravado.** Vai para o registro do turno, para que qualquer erro possa ser reexecutado com o mesmo contexto.
4. **Tem teste próprio.** Dado um estado, o teste confere se o envelope traz a expectativa certa (apontando para a última fala enviada), a agenda certa, a lista fechada certa e o contexto operacional certo, sem chamar modelo. Expectativa que não corresponde à última fala, assunto ativo que não existe ou pergunta de escolha sem opções reprovam na F3: o modelo não é chamado.

Fontes: [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), Anthropic, 2025; [LLMs Get Lost In Multi-Turn Conversation](https://arxiv.org/abs/2505.06120), Laban et al., ICLR 2026.

## Registro do turno — o controle em paralelo

O controle da conversa não depende de o extrator ter rodado bem. Enquanto o turno acontece, o código escreve um registro por turno, passo a passo, inclusive quando o extrator falha. É o que torna a extração auditável.

| Campo | O que guarda |
| --- | --- |
| Identificação | Conversa, turno, versão do agente, do prompt e do schema |
| Envelope | O contexto usado na interpretação, pseudonimizado |
| Tradução bruta | Exatamente o que o extrator devolveu |
| Verificação da tradução (F4) | Trechos aceitos, trechos que caíram e por quê, resíduo fora dos trechos |
| Ligações (F4b) | Para cada trecho: alvo, classe, resposta, âncora; conferida ou marca não conferida; o apontamento do modelo quando houve |
| Efeito da expectativa | Qual expectativa foi cumprida, substituída ou ignorada, e o efeito aplicado |
| Investigar | Por ponta: situação, fatos que respondem, fatos fora do pedido, fonte; lacunas de cobertura abertas |
| Decisão | Movimento escolhido e a guarda (G0 a G8) que disparou |
| Agenda antes e depois | Assuntos, situações, pontas e fatos ditos, com a versão do estado |
| Fala enviada | Texto, movimento e expectativa gravada |
| Custo e latência | Por passo |

Regras: o registro só recebe acréscimos, nunca edição; quem escreve é o código, nunca o modelo; ele alimenta o trace do Langfuse e a suíte de erros. A sessão do Langfuse é a conversa e o trace é o turno; os mesmos dois ids (`conversa_id`, `turno_id`) estão em todas as tabelas, no trace e na tabela de alertas, de modo que abrir uma lacuna leva ao turno e o turno leva à conversa inteira. Com ele dá para fazer o **replay do turno**: rodar de novo o extrator com o mesmo envelope, quantas vezes for preciso, para saber se o erro é estável ou aleatório; e, com a tradução e os apontamentos gravados, rodar o núcleo sem modelo e chegar ao mesmo estado. A visão de leitura é uma consulta sobre registro e mensagens, na ordem: o que a IA enviou, o que esperava, o que o cliente escreveu, como foi lido e ligado, o que foi decidido.

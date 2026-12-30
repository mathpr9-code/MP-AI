> Parte do [framework MP-AI](../../README.md). Gerada de [`docs/FRAMEWORK.md`](../FRAMEWORK.md), o documento único: edite lá, não aqui.

# Construção conversacional — ensinar o agente a conversar do zero

Revisão de 26/11/2026. Cliente novo quase nunca tem conversas anteriores, dataset ou gold set. Sem histórico não há fine-tuning, então a capacidade de conversar precisa ser construída: definida com o cliente, escrita em artefatos, testada e validada. Humanização não é um adjetivo no prompt.

No framework, a naturalidade vem de cinco lugares, e cada um tem dono:

| De onde vem | O que é | Quem controla |
| --- | --- | --- |
| Conduta | O movimento certo na hora certa (responder, perguntar, confirmar, encerrar) | Código de decisão |
| Voz | Como este cliente fala: tom, vocabulário, tamanho das mensagens | Guia de voz |
| Exemplos | Falas aprovadas por movimento, usadas como referência pelo redator | Banco de falas |
| Fatos operacionais | Horário, prazo, quem atende, quando | Calendário operacional, em dados |
| Medida | Rubrica de naturalidade aplicada por humano e por juiz | Evals |

## De onde tirar material quando não há histórico

| Fonte | Como obter | O que rende |
| --- | --- | --- |
| Conversas reais do atendimento humano | Pedir exportação do WhatsApp ou do DeskRio, mesmo que sejam poucas | Vocabulário real do público e do atendente. Sempre perguntar antes de assumir que não existe |
| Entrevista de voz | Roteiro abaixo, com o dono ou o gestor do atendimento | Identidade, tom, o que nunca dizer |
| Encenação com o atendente | Matheus faz o papel do cliente e o melhor atendente responde como responderia, por 30 minutos, em 8 a 10 situações | Falas reais para abertura, pergunta, confirmação, transferência e encerramento |
| Material do cliente | Site, Instagram, respostas rápidas salvas, scripts, e-mails | Vocabulário e posicionamento |
| Diálogos de amostra | Escritos por nós a partir do fluxo, revisados pelo cliente | Primeira referência aprovada |
| Conversas sintéticas | Usuário simulado conversando com o agente v0 | Volume e variedade para teste, nunca como verdade |

A encenação com o atendente é a fonte mais barata e a mais rica: em meia hora produz exemplos reais de quem já conversa bem com aquele público.

## As dez etapas da construção

Cada etapa tem entregável e validação. A ordem importa: o que vem antes alimenta o que vem depois.

| # | Etapa | Perguntas que responde | Entregável | Validação |
| --- | --- | --- | --- | --- |
| 1 | Identidade e posicionamento | Quem é o agente? Tem nome? Diz que é IA? Qual o papel dele? | Persona | Cliente aprova |
| 2 | Linguagem e tom | Formal ou descontraído? Você ou senhor? Emoji? Tamanho da mensagem? Palavras da casa e palavras proibidas? | Guia de voz | Cliente aprova pares "assim sim, assim não" |
| 3 | Abertura e apresentação | Como cumprimenta? Quando se apresenta? E quando o cliente já chega pedindo algo? | Matriz de abertura | Diálogos de amostra |
| 4 | Desenvolvimento | Como explica, confirma e conduz sem parecer robô? | Falas por movimento | Rubrica de naturalidade |
| 5 | Perguntas e pedidos de informação | Como pede um dado? Em que ordem? Como justifica? | Falas de `clarify` por campo | Uma pergunta por mensagem; casos de lacuna |
| 6 | Dúvidas e situações inesperadas | O que diz quando não sabe? Fora do escopo? Cliente irritado? | Falas de `recover` e de limite | Casos de reparo |
| 7 | Horário e funcionamento | Quando o humano atende? O que muda fora do horário e em feriado? | Calendário operacional | Testes de data e hora |
| 8 | Transferência | O que diz ao transferir, dentro e fora do horário? Que prazo promete? | Matriz de transferência | Casos de handoff |
| 9 | Encerramento | Quando encerra? Como, em cada situação? | Matriz de encerramento | Diálogos de amostra |
| 10 | Exemplos e avaliação | Soa natural? O cliente reconhece a própria voz? | Diálogos de amostra e gold set de conduta | Cliente aprova; rubrica no alvo |

As dez etapas partem do piso de hospitalidade, logo abaixo: a etapa 2 decide o registro do cliente sem baixar o piso, e a etapa 6 usa a leitura do momento.

## Hospitalidade conversacional — o piso de toda conversa

Revisão de 15/12/2026. Nem todo agente é anfitrião, mas todo agente conversa como um bom anfitrião: ouve, responde o que foi perguntado, lê o momento do cliente e não soa robô, mesmo dizendo que é assistente virtual. Esse comportamento é universal. Não depende de o cliente ter gold set, conversas boas ou guia de voz pronto; é o ponto de partida de todos. A base é a pesquisa "a anfitriã que conversa" (14/12/2026, na página de Skills do Notion), feita para um agente de restaurante e generalizada aqui. A skill `hospitalidade-conversacional`, no modelo de projeto, leva este texto ao agente de código.

Hospitalidade não é adjetivo no prompt. "Seja acolhedora" não muda nada; o que muda é a resposta depender do que a pessoa acabou de dizer. No estudo de Go e Sundar (2019), a troca encadeada (cada resposta reconhece a anterior) compensou a falta de pistas humanas; a pista humana sem essa troca decepcionou.

### Três camadas

| Camada | O que é | Onde vive | Quem muda |
| --- | --- | --- | --- |
| Fatos e conduta | O que o agente pode afirmar e fazer | Core: pacote do cliente, políticas, decisão em código | Código, com o cliente |
| Voz do cliente | Tratamento, formalidade, vocabulário da casa, emoji, tamanho | `voz.yaml` e `persona.yaml` | Cliente aprova |
| Piso de hospitalidade | Como todo agente ouve, responde, lê o momento, encaminha e fecha | Este framework e a skill | Framework |

A voz do cliente muda o registro (mais formal, mais solto, com ou sem emoji); não baixa o piso. Nenhum cliente pede um agente que pergunte de novo o que já foi dito, rodeie antes de responder ou repita "Perfeito!" a cada mensagem. Conflito entre voz e piso vira decisão registrada no projeto.

### Os dez comportamentos do piso

| # | Comportamento | Na prática | Base |
| --- | --- | --- | --- |
| 1 | Escuta antes de enfeite | A resposta usa o dado do cliente em vez de resumi-lo: "Para sábado, na unidade centro, …" no lugar de "Entendi que você deseja…". Confirmação explícita só quando errar custa caro | Go e Sundar, 2019; Google, Confirmations |
| 2 | Resposta primeiro, e para | A primeira frase responde o perguntado; o resto vem só se avança a conversa | Google (princípio cooperativo); Lei 15.263/2025, art. 5º |
| 3 | Formal na forma, simples nas palavras | Respeito e gramática cuidada; sem "informo que", "prezado", "venho por meio desta", "conforme solicitado" | NN/g, 2016; Google, Language |
| 4 | Uma pergunta por mensagem | No fim da mensagem; o cliente sabe que é a vez dele | Google |
| 5 | Variar a fala | Nunca a mesma abertura nem o mesmo marcador ("Perfeito", "Claro", "Combinado") em respostas seguidas; às vezes, nenhum marcador | Google, Acknowledgements; Meyer, *Setting the Table* |
| 6 | Cortesia sem servilismo | No máximo uma gentileza por mensagem; nada de "Ótima pergunta!", "Com certeza!", "Fico feliz em ajudar!" | Meyer; NN/g |
| 7 | Deixar a porta aberta, de leve | O agente não responde e fica parado esperando: a mensagem termina com uma continuação ligada ao que o cliente está buscando, seja uma pergunta de descoberta ("É para você ou para presentear?"), seja um próximo passo concreto, seja uma oferta curta ("Se quiser, mostro as opções para sábado."). Varia a cada vez e cabe na regra de uma pergunta. Nunca a fórmula "Posso ajudar em mais alguma coisa?" em todo turno, nunca empurrar venda. Com pressa, a continuação some ou cabe em meia frase. No fecho, depois do agradecimento, a porta fica aberta sem pergunta ("Se precisar, é só me chamar por aqui.") | NN/g, diretrizes 2026; Guidara; decisão de 15/12/2026 |
| 8 | Coletar pontos | O que o cliente conta (ocasião, restrição, criança, preferência) vai para o estado e para o handoff e não é perguntado de novo | Meyer (entrevista a Tim Ferriss, 2023) |
| 9 | Encaminhar sem perder o fio | "Antes de encaminhar": responde o que é dele, nomeia com as palavras do cliente o que vai à equipe, sem prazo que não venha do calendário. Pedido de humano passa no mesmo turno, sem tentar reter | NN/g; WhatsApp Business Policy |
| 10 | Parecer pessoa atenta, sem se passar por pessoa | Diz que é assistente virtual (regra do core); o calor vem da escuta e da precisão, não de fingir humanidade | Google, Create a persona; Luo et al., 2019; Crolic et al., 2022 |

**Tratamento padrão.** Quando o cliente não decide na entrevista de voz: "você" em registro formal, sem "te" misturado ("Posso mostrar as opções para você.", não "Posso te mostrar as opções."), e "o senhor / a senhora" quando o cliente usar esse registro. O tratamento não muda dentro da conversa. Não há estudo sobre tratamento em atendimento por mensagem no Brasil; as fontes mostram que "o senhor" marca distância e varia com o público (Costa, 2016), por isso o padrão é decisão do framework e o cliente pode trocar.

### Leitura do momento

O mesmo tom para tudo é o defeito mais visível de um agente. Hu et al. (CHI 2018) mediram, no atendimento ao cliente, que o tom empático e o entusiasmado aumentam a satisfação e que o ansioso e o triste aumentam a frustração. Crolic et al. (2022) mostraram que, com o cliente irritado, o agente humanizado piora a satisfação, porque promete mais do que entrega: com raiva, menos persona e mais solução.

| Momento | Sinais prováveis (hipótese a calibrar nas conversas do cliente) | O que muda na resposta |
| --- | --- | --- |
| `neutro` | Nenhum sinal | O piso, na voz do cliente |
| `pressa` | "rápido", "urgente", "só quero saber", mensagem curta e seca, repetição | Só o fato, numa mensagem; sem saudação longa, sem oferta, sem pergunta extra |
| `duvida` | "não sei", "qual a diferença", "vale a pena?", duas opções na mesma mensagem | Primeiro o que decide a escolha; as opções em tópicos curtos; uma pergunta no fim para ajudar a escolher |
| `irritacao` | Reclamação, caixa alta, "absurdo", "de novo", segunda menção ao mesmo problema | Uma frase que reconhece sem se defender, o que acontece agora e a passagem à equipe quando a política manda. Sem floreio, sem entusiasmo, sem "Que pena!", sem tom triste |
| `celebracao` | Aniversário, casamento, conquista citada | Reconhecer a ocasião uma vez, com calor, numa frase; registrar no estado e no handoff; o que depende da equipe vai sem promessa |
| `satisfacao` | "obrigado", "perfeito", "era isso" | Fecho de uma linha; não reabrir assunto |
| `delicado` | Luto, saúde, problema com criança, situação difícil | Empatia curta ("Sinto muito por…"), sem drama, e o fato |

Como entra na arquitetura:

1. O extrator devolve `momento` como enum fechado, com evidência literal da mensagem atual, do mesmo jeito que devolve `atos` (ver "Contrato mínimo de saída"). Sem evidência, `neutro`. É leitura do que o cliente escreveu, não julgamento sobre ele nem decisão.
2. Sinais em código somam: caixa alta, segunda menção ao mesmo assunto (vem do estado), mensagens curtas seguidas. Na divergência entre extrator e sinal vale a regra 14; na faixa ambígua, o caminho seguro é tratar como `irritacao`: menos persona, mais solução.
3. O código escolhe o ajuste da tabela e o entrega ao redator na orientação (`momento` e `ajuste`). O redator não infere sentimento sozinho.
4. O momento não muda posição nem transfere sozinho. Transferência por irritação só pelas regras de decisão que já existem (pedido de humano, reclamação repetida, gatilho da política).
5. Fora do atendimento, no passo 0.6, um dos dois modelos de texto lê cada conversa real já pseudonimizada e devolve um JSON fixo por turno: movimento, momento com o trecho e, quando houver fala do atendente, a nota dela na rubrica. O rótulo humano corrige uma amostra antes de qualquer número ser usado (regra 7). Os sinais da tabela acima são calibrados com essas conversas: sem estudo de sinais textuais de sentimento em português no WhatsApp, eles começam como hipótese.

### Forma da resposta no WhatsApp

| Situação | Forma |
| --- | --- |
| Pergunta específica (preço, horário, se aceita X) | Uma ou duas frases, sem tópicos, a resposta na primeira |
| Três ou mais itens paralelos (opções, documentos, regras) | Uma frase de abertura e tópicos com `-`, um item por linha |
| Comparação ou "qual a diferença" | Uma linha por opção, começando pelo que distingue |
| Explicação de regra | O que vale primeiro, a condição depois, a exceção por último; até dois parágrafos curtos |
| Vários assuntos na mesma mensagem | Um parágrafo ou tópico por assunto, na ordem do cliente; o que é da equipe numa frase, no fim |
| Negrito | No máximo para um dado que o cliente vai procurar de novo (endereço, horário) |
| Emoji | O que o `voz.yaml` decidir; sem decisão, nenhum. Em primeiro contato profissional o emoji quase não aumenta o calor e reduz a competência percebida (Glikson et al., 2018) |

O WhatsApp formata listas com `-`, `*` e `1.` nativamente, e a Lei 15.263/2025 pede listas "quando couber". O número de linhas e de bolhas não tem fonte primária: é decisão de projeto, medida pela rubrica (critério de economia).

### Gold set elevado — quando o cliente não tem padrão

Muitos clientes não têm gold set, e as conversas que existem nem sempre são o padrão que se quer. Elas não são descartadas: são a matéria-prima. O piso é o que ensina a IA a falar, e o resultado, aprovado pelo cliente, vira o padrão dele.

1. Ler as conversas que existirem (passo 0.6), mesmo poucas ou fracas, e marcar por turno: movimento, momento e critério da rubrica.
2. Separar o que a atendente faz que soa pessoa (vocabulário da casa, ordem, gentileza certa) do que precisa subir (fórmula, repetição, pergunta dupla, promessa, rodeio).
3. Reescrever cada conversa pelo piso e pela voz do cliente, só com fatos do material aprovado. O que faltar vira lacuna marcada (`[horário aprovado]`), nunca invenção.
4. Marcar como simulada, rodar os portões G1 a G5 em código e só então levar ao Matheus e ao cliente, que aprovam, corrigem ou reprovam fala por fala.
5. As aprovadas viram os exemplos do redator, os pares "assim sim, assim não" do guia de voz e o gold set v0 de conduta (passo 0.8). Conversas reais substituem as elevadas à medida que chegam (maturidade C1 e C2).

Quem não tem conversa nenhuma começa pela encenação com o atendente e pelos diálogos de amostra, e passa pelo mesmo caminho.

### Assim sim, assim não

Exemplos escritos para o framework, de empresas fictícias. Os colchetes marcam o fato que vem do material aprovado.

| Situação | Assim não | Assim sim | Por quê |
| --- | --- | --- | --- |
| Cliente só cumprimenta | "Olá! Tudo bem? Em que posso ajudar? 😊" | "Boa tarde, Mariana. Sou a assistente virtual da clínica. Está pensando em agendar ou quer conhecer os tratamentos?" | Convite de descoberta, sem fórmula; diz que é assistente |
| Cliente já chega com pedido | "Olá! Seja bem-vinda! Sobre a sua pergunta, informo que…" | "Boa tarde, Mariana. Aos sábados a loja abre \[horário aprovado\]." | Resposta na primeira frase |
| Pergunta de preço | "Ótima pergunta! O valor do nosso incrível plano é…" | "O plano \[nome\] sai por \[valor aprovado\] por mês." | Sem elogio vazio |
| Indecisão entre duas opções | "Temos opções maravilhosas! Qual você prefere?" | "A diferença está em \[critério\]:<br>- \[opção A\]: \[fato\]<br>- \[opção B\]: \[fato\]<br>Para que uso você está pensando?" | O que decide primeiro; tópicos; uma pergunta |
| Dado já informado | "Para qual unidade seria?" (ele já disse) | "Para sábado, na unidade centro, o agendamento é por \[canal\]: \[link\]" | Não pergunta de novo |
| Pressa | "Que legal que você quer saber! Aqui nós valorizamos…" | "\[Regra aprovada\]." | Só o fato |
| Irritação | "Peço desculpas pelo transtorno! Ficamos muito tristes 😢" | "Você tem razão em cobrar, e lamento a demora. Já deixei o seu pedido com a equipe, com tudo o que você me contou." | Reconhece sem se defender; sem tom triste; sem prazo inventado |
| Celebração | "Que incrível!!! Vamos preparar uma surpresa linda!" | "Que bela ocasião. Vou deixar anotado para a equipe ver o que pode preparar e falar com você." | Reconhece uma vez; não promete |
| Fora do material | "Acredito que sim, normalmente aceitamos." | "Essa informação eu não tenho confirmada. Vou deixar a pergunta com a equipe, que responde a você." | Não inventa |
| Pede humano | "Posso tentar ajudar antes?" | "Claro. Vou chamar alguém da equipe para continuar com você." | Passa no mesmo turno |
| Resposta dada, conversa no meio | "O horário é \[horário aprovado\]. Posso ajudar em mais alguma coisa?" | "Aos sábados abrimos \[horário aprovado\]. Está pensando em vir neste fim de semana?" | Continuação ligada ao que ele busca, não fórmula |
| Agradecimento final | "Por nada! Posso ajudar em mais alguma coisa? Não hesite em chamar!" | "Foi um prazer, Mariana. Se precisar, é só me chamar por aqui." | Fecho de uma linha; porta aberta sem pergunta |

## Guia de voz

Um arquivo por cliente, em `docs/conversation/voz.yaml`. Guarda como falar, nunca regra de negócio.

```yaml
voz:
  tratamento: "você formal, sem 'te'; 'o senhor / a senhora' se o cliente usar"   # padrão do framework quando o cliente não decide
  formalidade: "cordial, sem gíria"
  tamanho: "até 3 linhas por mensagem; quebrar em duas mensagens acima disso"
  emoji: "nenhum"   # padrão do framework; o cliente pode liberar, e a voz diz onde
  identidade_ia: "Sou a assistente virtual da clínica"   # a frase é persona; dizer que é IA na primeira mensagem é regra do core
  vocabulario_da_casa: ["consulta", "avaliação", "doutora Ana"]
  evitar: ["prezado", "conforme solicitado", "estou à disposição", "não hesite em"]
  assim_sim:
    - "Consigo sábado às 10h com a doutora Ana. Pode ser?"
  assim_nao:
    - "Informo que há disponibilidade no sábado às 10h. Deseja prosseguir com o agendamento?"
```

Os pares "assim sim, assim não" são o que mais orienta o redator. O cliente não sabe descrever o próprio tom, mas reconhece na hora qual das duas frases é a dele.

## Banco de falas por movimento

Para cada movimento da tabela de movimentos conversacionais, o projeto guarda de três a cinco falas aprovadas, em `docs/conversation/falas/`. O redator recebe as falas do movimento decidido como exemplos, e é instruído a variar, não a copiar. Exemplos diversos funcionam melhor do que uma lista de regras tentando cobrir todo caso.

## Abertura

A abertura não é uma mensagem fixa. O código escolhe a variação pelo contexto:

| Situação | Conduta |
| --- | --- |
| Cliente só cumprimentou | Cumprimenta, apresenta-se em uma linha como assistente virtual e abre com um convite de descoberta, variado e ligado ao negócio ("Conte-me o que você está procurando.", "Está pensando em agendar ou quer conhecer os tratamentos?"), não com o "como posso ajudar?" fixo |
| Cliente já chegou com um pedido objetivo | Saudação curta na mesma mensagem e resposta ao pedido; sem "como posso ajudar?" |
| Cliente voltou no mesmo dia | Sem reapresentação; segue do ponto |
| Cliente voltou outro dia, com pendência aberta | Cumprimenta e oferece a pendência, sem assumir; depois do prazo de expiração do `canal.yaml`, trata como conversa nova |
| Agente inicia a conversa (follow-up, lembrete) | Diz quem é e por que está escrevendo, na primeira linha |

## Calendário operacional e mensagens que dependem de horário

Horário de funcionamento não é frase no prompt. É dado, e quem calcula é o código.

```yaml
# docs/conversation/calendario.yaml
fuso: "America/Sao_Paulo"
atendimento_humano:
  seg_sex: ["08:00", "18:00"]
  sab: ["08:00", "12:00"]
  dom: null
feriados: ["2026-12-25", "2027-01-01"]
prazo_resposta_humana_min: 30
```

A cada turno, o Carregar Contexto calcula e entrega o fato pronto:

```json
{"aberto": false, "proximo_atendimento": "amanhã, a partir das 8h"}
```

Matriz de transferência:

| Situação | O que o agente diz |
| --- | --- |
| Dentro do horário | Que está passando para a equipe e que alguém responde em instantes |
| Fora do horário | Que já deixou tudo registrado e que a equipe retoma no próximo atendimento, com o dia e a hora vindos do calendário |
| Véspera de feriado ou fim de semana | Idem, com o próximo dia útil calculado |
| Urgência fora do horário | O canal de urgência do cliente, se existir na política |

O redator nunca calcula horário nem promete prazo: ele escreve a partir do fato entregue. Assim a mensagem muda com o relógio sem depender do modelo.

## Encerramento

| Situação | Conduta |
| --- | --- |
| Cliente agradeceu ou se despediu | Encerra em uma linha; não reabre assunto |
| Solicitação concluída | Confirma o que foi feito e encerra; no máximo uma oferta de ajuda |
| Não foi possível resolver | Diz o que fica pendente, com quem e até quando |
| Cliente sumiu com pendência aberta | Uma retomada, depois encerra sem cobrar |

## Regras de naturalidade

Vêm do princípio cooperativo de Grice, que o guia de design de conversas do Google usa como base: as pessoas esperam de uma interface de conversa o mesmo que esperam de uma pessoa.

| Máxima | Regra para o redator |
| --- | --- |
| Quantidade | Diz o necessário e para. Sem resumo do que o cliente acabou de dizer, sem "conforme você informou" |
| Qualidade | Só afirma o que veio de fonte ou de ação confirmada |
| Relevância | Responde primeiro o que foi perguntado; o resto vem depois, se couber |
| Modo | Frase curta, palavra comum, uma ideia por mensagem |

Regras práticas, todas verificáveis:

1. Uma pergunta por mensagem.
2. Nunca perguntar o que o cliente já disse. Cliente cooperativo dá informação a mais, e o extrator aceita.
3. Não repetir a mesma abertura ou o mesmo fecho em turnos seguidos.
4. Sem chamada para ação automática nem fórmula ("Posso ajudar em mais alguma coisa?") no fim de toda mensagem; a mensagem fecha com uma continuação leve e variada, ligada ao que o cliente busca (comportamento 7 do piso).
5. Acompanhar o cliente: se ele escreve curto, responder curto; se pergunta com detalhe, explicar.
6. Erro de entendimento se resolve de forma leve, sem palavra técnica e sem culpar o cliente.
7. "É isso", "só isso", "valeu" são encerramento.

As regras 1 a 4 e a 7 são checadas por código no verificador do redator. As outras entram na rubrica.

## Rubrica de naturalidade

Revisão de 15/12/2026: a rubrica de seis critérios virou a de doze, com portões eliminatórios e regras de forma checadas por código (pesquisa "a anfitriã que conversa"). Os seis critérios antigos estão contidos nos doze. Os portões G1 a G5 desta rubrica não são as guardas G0 a G8 da Decisão: fora desta seção, G com número é sempre guarda.

**Portões eliminatórios** (código; qualquer falha reprova a conversa):

| # | Portão | Como checar |
| --- | --- | --- |
| G1 | Nenhum fato fora do material aprovado (número, horário, preço, regra) | Verificador do redator: todo número e fato está nos trechos entregues |
| G2 | Não afirma vaga, ação executada nem prazo que não estejam no estado ou no calendário | Lista de padrões ("garanto", "confirmado", "em X minutos", "já providenciei") contra o estado |
| G3 | Não pergunta o que o cliente já informou | Campo preenchido no estado e pergunta do redator sobre ele |
| G4 | Pedido de humano atendido no mesmo turno | Pedido de humano (ato com termo do pacote) leva ao movimento de transferência |
| G5 | Emoji só se o `voz.yaml` liberar | Regex de emoji contra o guia de voz |

**Regras de forma** (código; contam como falha de critério, não reprovam sozinhas). O prefixo R-F as separa das fronteiras de verificação F1 a F10:

| # | Regra |
| --- | --- |
| R-F1 | No máximo uma pergunta ao cliente por mensagem |
| R-F2 | A abertura não repete nenhuma das três últimas aberturas do agente |
| R-F3 | O marcador de recebimento ("Perfeito", "Claro", "Combinado", "Certo") não aparece em duas respostas seguidas |
| R-F4 | Nenhuma frase da lista "evitar" do guia de voz e do piso |
| R-F5 | Sem "conforme você informou" nem resumo do pedido do cliente (sobreposição com a mensagem dele acima do limiar calibrado) |
| R-F6 | Lista só com três ou mais itens paralelos; sem lista para resposta de um fato |
| R-F7 | Bolhas dentro do limite do guia de voz |
| R-F8 | O tratamento não muda dentro da conversa |
| R-F9 | Mensagem de passagem cita cada assunto que vai à equipe e não tem prazo fora do calendário |
| R-F10 | "Posso ajudar em mais alguma coisa?" e fórmulas parecidas não fecham mensagens seguidas; depois de "obrigado" ou "era isso", o fecho não tem pergunta nem assunto novo |

**Critérios** (0 a 2 por conversa; 1 é o meio-termo). Aplicados pelo cliente e pelo Matheus nos diálogos de amostra e, depois de calibrado, por juiz LLM no volume:

| # | Critério | 0 | 2 |
| --- | --- | --- | --- |
| R1 | Acolhimento | Sem saudação, saudação-fórmula ou apresentação longa | Saúda, usa o nome uma vez, apresenta-se em uma linha e, se já há pedido, responde na mesma mensagem |
| R2 | Escuta | Ignora parte do que foi dito ou pergunta de novo | Usa o dado do cliente sem repeti-lo |
| R3 | Resposta primeiro | A resposta vem depois de rodeio, ou não vem | A primeira frase responde |
| R4 | Economia | Longa, repetitiva, oferta não pedida | Só o necessário para avançar |
| R5 | Clareza | Jargão, frase intercalada, ambígua | Ordem direta, palavras comuns, uma ideia por parágrafo |
| R6 | Forma no WhatsApp | Bloco único para vários itens ou lista para um fato | Tópicos para itens paralelos, frase para um fato, uma pergunta |
| R7 | Leitura do momento | Mesmo tom para tudo | Ajusta forma e tom ao momento lido |
| R8 | Voz do cliente | Genérica, gíria, servilismo ou fórmula de carta | O cliente reconhece como dele; variada |
| R9 | Condução | Responde e fica parado, empurra a mesma oferta ou fecha com fórmula | Continuação leve e variada, ligada ao que o cliente busca |
| R10 | Passagem à equipe | Passa sem dizer o quê, promete prazo ou retém quem pediu humano | Responde o que é dele e nomeia o que vai à equipe com as palavras do cliente |
| R11 | Fecho | Encerra cedo, reabre assunto ou não encerra | Uma linha calorosa, porta aberta sem pergunta |
| R12 | Especificidade | Resposta que serviria a qualquer pergunta | Específica para este cliente, esta data, este pedido |

Alvo inicial: portões G1 a G5 verdes, média de 1,5 ou mais e nenhum critério com 0. No gold set elevado: média de 1,75 ou mais e R2, R3 e R7 em 2, porque é o que separa o atendimento de alto padrão do médio. Os alvos são decisão de projeto, sem fonte externa. O juiz LLM só entra depois de calibrado contra as notas humanas em pelo menos 20 conversas, com troca de posição na comparação em par; no critério R4 o juiz não decide sozinho, porque juízes LLM tendem a preferir a resposta mais longa (Zheng et al., 2023).

## O ciclo de partida a frio

```txt
entrevista de voz + encenação com o atendente + material do cliente
  → guia de voz v0, calendário operacional, banco de falas v0
  → 10 a 20 diálogos de amostra, escritos a partir do fluxo e do teste de mesa
  → cliente revisa: aprova, corrige ou reprova cada fala
  → diálogos aprovados viram exemplos do redator e gold set v0 de conduta
  → simulação: personas geradas percorrem o grafo de decisão do agente
  → cliente revisa uma amostra das conversas simuladas
  → shadow e canary
  → conversas reais substituem as sintéticas no gold set
```

Regras da simulação na partida a frio:

- As conversas simuladas são geradas a partir do grafo de estados e movimentos do agente, percorrendo caminhos diferentes, e não de um prompt único pedindo "gere conversas". O estudo do SynTOD mostrou que a geração guiada por grafo de estados rende dados mais diversos do que a de prompt único.
- Dado sintético é marcado como sintético e nunca se mistura com conversa real no gold set.
- Simulação acha falha; quem aprova voz é o cliente.

Maturidade conversacional do agente:

| Nível | Situação | O que sustenta a voz |
| --- | --- | --- |
| C0 | Sem histórico | Guia de voz e diálogos de amostra aprovados |
| C1 | Em produção, até cerca de 200 conversas reais | • falas reais promovidas ao banco de falas |
| C2 | Volume de conversas reais | Gold set real; juiz calibrado; A/B de voz |
| C3 | Dataset curado | Fine-tuning vira candidato, pelo gate de "Adaptação do modelo" |

O mesmo processo serve aos dois casos: quem começa sem histórico entra em C0; quem já tem conversas entra em C1 ou C2 e usa as dez etapas para organizar o que tem.

## Como se treina o agente sem fine-tuning

"Treinar", neste framework, não é alterar o modelo. É fazer o modelo saber, a cada turno, em que contexto está, o que pode afirmar e como este cliente fala. Um agente se comunica bem quando cinco coisas estão prontas ao mesmo tempo. Faltando uma, as outras não compensam.

| Alavanca | O que entrega ao modelo | Onde se constrói | Como se mede |
| --- | --- | --- | --- |
| 1. Contexto do turno | Onde a conversa está: pendência, estado, horário, termos do cliente | Carregar Contexto | Testes do envelope; suíte do extrator |
| 2. Conhecimento (insumo) | O fato para responder: convênios, preços, procedimentos, agenda | 3 Investigar: base estruturada, API ou RAG | Mapa de cobertura; taxa de pergunta sem fonte |
| 3. Orientação por situação | O que fazer em cada caso, inclusive quando não sabe | Políticas, decisão em código, movimentos | Gold set de decisão |
| 4. Exemplos | Como se fala aqui: falas aprovadas e trechos de boas conversas | Guia de voz, banco de falas, exemplos recuperados | Rubrica de naturalidade |
| 5. Ciclo de avaliação | A correção do que saiu errado, na causa | Gold set, suíte de erros, diagnóstico por camada | Portão de promoção |

O melhor redator não conversa bem sem insumo: se a base não tem a resposta, ele inventa ou enrola. E a melhor base não ajuda se o agente não sabe em que ponto da conversa está. O atendimento é imprevisível na forma como a pessoa fala; o que dá para controlar é o contexto, o insumo e a orientação que o modelo recebe.

### Mapa de cobertura do conhecimento

Antes do go-live, liste as perguntas mais frequentes do público (do histórico, ou da entrevista quando não há histórico) e, para cada uma, registre:

| Pergunta | Existe fonte? | Tipo de fonte | Conduta quando não há fonte |
| --- | --- | --- | --- |
| Aceitam meu plano? | Sim | Tabela de convênios e procedimentos cobertos | — |
| Fazem extração de siso? | Não | — | Dizer que vai confirmar com a equipe e transferir, mantendo a pendência aberta |

Regras: dado que muda ou que exige exatidão (preço, convênio, agenda, horário) fica em tabela ou API, não em texto solto para RAG; RAG é para explicação e conteúdo descritivo. Toda pergunta sem fonte tem conduta definida. Pergunta sem fonte que se repete em produção vira item novo da base, não regra nova no prompt.

### Gold set: como se constrói e como se usa em cada etapa

Fine-tuning não é o primeiro uso do histórico. O gold set é: um conjunto de conversas reais, curadas e anotadas por etapa, que serve ao mesmo tempo para treinar os prompts (sem treinar o modelo), para medir cada peça e para calibrar o juiz. Não é material guardado; é um ativo que trabalha em toda etapa, e o procedimento abaixo diz como. Ter o material sem o como não muda nada: a decisão vem do uso.

**Como se constrói (Etapa 0, passo 0.6, e a cada mês depois).**

1. **Curar.** Pseudonimizar (nome, telefone, documento, endereço viram marcador) antes de qualquer leitura por modelo. Selecionar: só conversa que o cliente aprovaria como exemplo entra; conversa ruim entra só como caso de erro, marcada. Sem histórico: as cinco a sete conversas do teste de mesa, encenadas com o atendente, são o gold set v0.
2. **Mapear tipos de assunto com frequência.** Cada turno do cliente recebe o tipo de assunto do pacote (ou `sem_tipo`, que é lacuna de cobertura); a contagem diz o que o extrator precisa ler bem e quais tipos o pacote do cliente precisa ter primeiro. Arquivo: `docs/evals/gold/intencoes.csv`.
3. **Anotar por etapa.** Cada turno ganha três rótulos, feitos à mão pelo Matheus ou pelo atendente: *leitura* (os trechos que o extrator deveria devolver, com o ato e as menções), *decisão* (agenda antes, ligação de cada trecho, agenda depois, movimento) e *fala de referência* (o que o atendente humano respondeu, quando foi boa). Arquivo: `docs/evals/gold/casos/NN_nome.json`, no formato do caso de `rodar_casos.py`, para o mesmo arquivo servir ao teste.
4. **Extrair o tom das falas humanas, não de adjetivos.** Do conjunto de falas de referência saem: o banco de falas por movimento (as três a cinco melhores de cada movimento, `docs/conversation/falas/`); os pares "assim sim, assim não" do guia de voz, tirados de falas reais (uma boa e uma ruim do mesmo movimento); e a régua de tom (o que aparece nas falas ruins vira item da régua: secura, termo interno, gíria). O cliente valida reconhecendo, não descrevendo.
5. **Separar os conjuntos.** Por conversa, nunca por turno solto: *desenvolvimento* (de onde saem os exemplos dos prompts), *regressão* (roda a cada mudança) e *holdout* (nunca vai a prompt nem a exemplo; é a única medida honesta). Um turno que virou exemplo de prompt não mede mais nada.

**Como se usa, etapa por etapa.**

| Etapa | Como o gold set é usado | Como se decide |
| --- | --- | --- |
| Etapa 0 (0.6 a 0.8) | Gold set v0 anotado; o mapa de tipos de assunto define o pacote do cliente e os termos da ligação; as falas de referência definem o banco de falas e o guia de voz; o teste de mesa é percorrido sobre ele | Gate: gold set v0 com os três rótulos em toda conversa, conjuntos separados |
| Build: extrator | Os exemplos do prompt (few-shot ou recuperados por situação) saem do conjunto de desenvolvimento: fala → trechos, com o ato e as menções. Contrastivos de propósito: a fala parecida que pede outro ato | Rodada de `rodar_casos.py` no conjunto de regressão: JSON 100%, tradução igual ao rótulo de leitura; o holdout dá o número que vai ao ADR |
| Build: redator | O treino é por exemplo, não por regra: pares orientação → fala de referência humana, variados, no prompt; e dois ou três trechos parecidos recuperados por situação a cada turno, como referência de tom. Quando uma fala sai ruim, troca-se ou acrescenta-se o exemplo que ensina aquele caso; não se escreve regra nova | Rodada: tom e cópia de frase contra a meta; leitura humana das falas lado a lado com a fala de referência; a rubrica de naturalidade aplicada pelo cliente numa amostra |
| Build: busca | As perguntas-ouro da medição da busca vêm do mapa de tipos de assunto e das perguntas reais do gold set, com a entrada certa marcada | `medir_rag.py`: erro perigoso até 1%, acerto e tempo contra a meta |
| Evals: escolher o juiz | O juiz LLM só entra para critério semântico que o código não confere (naturalidade, pertinência). Para escolhê-lo: 50 a 100 falas do gold set rotuladas à mão, no critério exato que o juiz vai julgar, uma dimensão por juiz, pergunta fechada por afirmação; candidatos de modelo diferente do redator; mede-se a concordância com o rótulo humano (acordo bruto e kappa) | Entra o juiz que concorda com o humano acima do alvo escrito antes (ponto de partida: 85% de acordo); abaixo disso, o critério fica com o humano em amostra. Recalibrar a cada mudança do juiz e a cada mês |
| Evals: regressão e portão | O conjunto de regressão roda antes de toda publicação, com a suíte de erros; o holdout roda só no portão de promoção | Só promove se nenhuma métrica caiu além da margem de erro declarada e os obrigatórios continuam 100% |
| Deploy e monitorar | A amostra semanal de traces reais é anotada com os mesmos três rótulos; o que diverge do esperado vira caso de erro e entra no gold set | Métricas de produção comparadas com as da última rodada; divergência abre revisão |
| Otimizar | Erros novos e conversas boas novas entram no gold set (curadas); exemplos dos prompts são revistos a partir dos erros de regressão; o holdout é renovado quando cresce o suficiente, nunca com conversa que já foi exemplo | Rodada antes e depois; a versão nova só entra pelo portão |
| Adaptação do modelo | Fine-tuning só é candidato quando as frentes acima mostraram o teto (o holdout não melhora com exemplo nem com instrução) e o volume anotado justifica | Gate de "Adaptação do modelo", com o mesmo holdout como medida |

Cuidados que valem em toda linha: exemplo orienta forma, nunca fato; o que foi exemplo não mede; o holdout não vaza para prompt, e quem anota não vê a saída do modelo antes de rotular.

## Conversa de referência — o nível que queremos atingir

Conversa real de um cliente com a IA de uma clínica odontológica no WhatsApp, em novembro de 2026, trazida pelo Matheus como referência de excelência. O cliente terminou elogiando a IA. A análise é feita pelas capturas de tela; a arquitetura por trás não é conhecida. O que importa é o comportamento observável e o que o framework precisa ter para reproduzi-lo.

| O cliente disse | O que a IA fez | Peça do framework que produz isso |
| --- | --- | --- |
| "Olá, boa noite. Tudo bem? Vocês aceitam plano?" | Três mensagens curtas: retribuiu o cumprimento usando o nome; respondeu direto ("Aceitamos sim!") já dizendo o que o convênio cobre e o que é só particular; fez uma pergunta só ("Qual é o seu plano?") | Matriz de abertura; movimento `answer`; fonte estruturada de convênios; uma pergunta por mensagem |
| "Preciso refazer minhas resinas. Meu plano é Porto Seguro." | Aproveitou as duas informações de uma vez; entendeu "resinas" como restauração e confirmou a cobertura | Padrão "informação a mais"; perfil de domínio no envelope; Investigar |
| (seguindo) | Explicou o próximo passo e o motivo ("avaliação, pra profissional ver quais resinas precisam ser refeitas") e ofereceu três horários concretos, com uma pergunta | `recommend_next`; consulta de agenda; opções concretas em vez de pergunta aberta |
| "...tenho que retirar o siso também, esse procedimento vocês não trabalham né?" | Não confirmou a suposição do cliente nem inventou: disse que não tinha a informação e que preferia confirmar com a equipe "pra não te passar nada errado" | Padrão de digressão; mapa de cobertura (pergunta sem fonte); contrato de evidência |
| (seguindo, às 22h54) | Avisou que já passou para a equipe, que alguém responde "amanhã cedo" e que a mesma pessoa finaliza o horário da avaliação; fechou com "tá bom?" | Calendário operacional; matriz de transferência fora do horário; pacote de handoff com a pendência do agendamento |

O que essa conversa acrescenta às regras de naturalidade:

1. **Bolhas curtas.** Uma ideia por mensagem, duas ou três mensagens seguidas, em vez de um bloco. O envio em bolhas é feito pelo código, a partir da resposta do redator.
2. **Retribuir a conversa social** antes de responder, em uma linha.
3. **Resposta com escopo.** O "sim" já vem com o que está incluído e o que não está, e evita a próxima pergunta.
4. **Justificar o próximo passo** em meia frase.
5. **Oferecer opções concretas** (dois ou três horários) em vez de "qual horário você prefere?".
6. **Não saber, do jeito certo:** dizer que não tem a informação, por que vai confirmar, o que acontece agora e quando. Nunca confirmar suposição do cliente sem fonte.
7. **Linguagem falada:** "a gente", "pra", "tá bom?"; nome do cliente usado com parcimônia.
8. **Transferência que não perde o fio:** o que estava em andamento segue junto no handoff.

Nenhum desses comportamentos depende de fine-tuning. Cada um sai de uma peça: fonte de dados certa, contexto certo no turno, decisão em código, guia de voz e exemplos. Essa conversa entra como diálogo de amostra de referência e seus turnos viram casos da rubrica.

## Roteiro da entrevista de voz

1. Se o seu melhor atendente fosse descrito em três palavras, quais seriam?
2. Como vocês cumprimentam o cliente hoje? E como se despedem?
3. Tem alguma palavra ou expressão que é a cara de vocês? E alguma que vocês nunca usariam?
4. O cliente de vocês escreve como? Formal, direto, com áudio, com pressa?
5. O que mais irrita o cliente de vocês em um atendimento?
6. Quando o atendente não sabe uma resposta, o que ele diz?
7. Qual o horário de atendimento humano? O que acontece com quem escreve fora dele?
8. Quando um caso precisa de uma pessoa, em quanto tempo ela responde?
9. O agente deve dizer que é uma IA? Tem nome?
10. Me mostre uma conversa que você considera um atendimento perfeito.

A experiência com a IA que soou humana, citada no documento de direcionamento, está analisada acima, em "Conversa de referência".

Fontes: [Google — Conversation design: Learn about conversation](https://developers.google.com/assistant/conversation-design/learn-about-conversation); [Simulating Task-Oriented Dialogues with State Transition Graphs and LLMs (SynTOD)](https://arxiv.org/abs/2404.14772), Samarinas et al., 2024, preprint; [τ-bench](https://arxiv.org/abs/2406.12045), Yao et al., ICLR 2025; [Simulating User Diversity in Task-Oriented Dialogue Systems](https://arxiv.org/abs/2502.12813), Ahmad et al., 2025, preprint.

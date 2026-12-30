> Parte do [framework MP-AI](../../README.md). Gerada de [`docs/FRAMEWORK.md`](../FRAMEWORK.md), o documento único: edite lá, não aqui.

# 5. Esclarecer — a pergunta mínima

Quem decide que falta algo é o código; o LLM só formula a pergunta.

Antes de perguntar, o código verifica nesta ordem:

1. O dado já está no histórico ou no estado?
2. Um sistema pode responder?
3. O cliente é a pessoa certa para responder, ou a lacuna é interna?
4. Qual o custo de seguir com a leitura mais provável e confirmar junto com a resposta?

Lacuna interna vai para Transferir, não para o cliente.

| Tipo de lacuna | De onde vem o sinal | Peça |
| --- | --- | --- |
| Campo obrigatório ausente | Código compara estado com campos exigidos | ESC1 — guiado por campo |
| Trecho sem âncora (ligação por apontamento, marca não conferida) ou texto sem trecho | Ligação (F4b) e cobertura (F4) | ESC2 — pergunta dirigida, citando o trecho ou dizendo o que foi entendido |
| A resposta muda com algo que o cliente não disse: o contexto do pedido (adulto ou infantil) ou o dono do fato (a unidade, o vendedor) | Investigar: ponta `a_esclarecer` com os contextos que a base tem | ESC4 — escolha, com as opções da base |
| Várias lacunas ao mesmo tempo | Código ordena pela que destrava mais; uma pergunta por mensagem | ESC3 — maior ganho de informação |
| Ação com consequência | Tipo de assunto com ação `executar`; sempre confirmação explícita | ESC4 — confirmação |
| Resposta do cliente não encaixou | Nenhuma ligação conferida à expectativa aberta | ESC5 — reparo: a expectativa continua aberta; pergunta de novo |
| O cliente não é a fonte | Política | ESC6 — esclarecimento com humano |

Parâmetros do canvas, como pontos de partida a calibrar: uma pergunta por turno; duas tentativas para a mesma lacuna antes de transferir; lista de condutas que exigem confirmação.

Toda pergunta sai do **catálogo de perguntas** do pacote do cliente e é gravada como expectativa, com as respostas que admite e o efeito de cada uma, antes do envio. Pergunta em que respostas opostas levam à mesma saída não entra no catálogo: "Antes de encaminhar, precisa de ajuda com mais algum assunto?" junta um aviso e uma pergunta, e "ok" e "não" querem dizer a mesma coisa; é erro de projeto, não de leitura. Lacuna de cobertura (assunto sem tipo, sem ação ou sem dado) não é lacuna do Esclarecer: vai para a tabela de alertas e para a equipe (ver "3 Investigar").

O benchmark CLAMBER (ACL 2024) relatou que LLMs têm dificuldade em identificar ambiguidade e que chain-of-thought e few-shot trouxeram ganho marginal em parte das tarefas. Por isso o gatilho fica em sinais que o código lê.

## Tipos de lacuna e conduta

| Tipo | Exemplo | Conduta |
| --- | --- | --- |
| Ambiguidade linguística | "Pode ser aquela opção", sem âncora clara | Perguntar qual opção, se a âncora não puder ser recuperada |
| Campo obrigatório ausente | Falta a data necessária para uma operação | Solicitar o campo específico |
| Conflito entre informações | Duas datas diferentes na conversa | Confirmar qual substitui a anterior |
| Contexto ou dono não definido | A resposta muda conforme algo que o cliente não disse: o contexto do pedido (adulto ou infantil) ou o dono do fato (a unidade, o vendedor) | Perguntar, com as opções que a base tem; opção sem dado não é oferecida. Se o cliente já disse, ou a base só tem uma resposta, responder direto |
| Pergunta repetida | O cliente pergunta de novo o que já foi respondido | Não é lacuna: responder de novo, de outro jeito, e perguntar se ficou alguma dúvida; na terceira vez, transferir |
| Fonte interna ausente (lacuna de cobertura) | O cliente pergunta um dado que a empresa deveria possuir e o pacote não tem | Nomear o assunto, gravar o alerta, levar no handoff; não obrigar o cliente a suprir a lacuna interna nem responder por aproximação |
| Risco ou autoridade | Solicitação que exige aprovação humana | Transferir ou solicitar aprovação; não tratar como simples esclarecimento |

## Política de perguntas

Uma boa política de esclarecimento:

- Pergunta apenas o que é necessário para avançar.
- Não devolve pedido amplo como pergunta: responde com o que a base tem do assunto e pergunta só quando a resposta depende do que o cliente ainda não disse.
- Uma pergunta por mensagem, do catálogo, gravada como expectativa antes de enviar.
- Prefere uma pergunta por vez quando as respostas dependem uma da outra.
- Não repete algo que já foi informado e validado.
- Não pergunta ao cliente dados que o sistema poderia consultar.
- Explica a razão quando a pergunta não é óbvia.
- Oferece alternativas quando isso reduz esforço.
- Preserva contexto e resposta anterior.
- Distingue "não sei", "não quero informar" e "não entendi".
- Para de insistir quando a pessoa não pode ou não deseja responder.

A decisão de perguntar considera a consequência de seguir com uma suposição, a capacidade do usuário de responder e o custo de mais um turno. Não otimizar apenas "quantas perguntas foram feitas": o objetivo é reduzir incerteza e aumentar a chance de resolução com o menor esforço razoável.

## Métricas de Esclarecer

- Precisão: perguntas realmente necessárias
- Recall: ambiguidades e lacunas relevantes identificadas
- Taxa de perguntas redundantes
- Taxa de pergunta ao interlocutor errado
- Número de turnos até a resolução
- Taxa de respostas úteis à pergunta
- Abandono após esclarecimento
- Sucesso da tarefa após a pergunta
- Esforço do usuário e qualidade da continuidade

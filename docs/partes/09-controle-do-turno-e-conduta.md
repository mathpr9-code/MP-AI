> Parte do [framework MP-AI](../../README.md). Gerada de [`docs/FRAMEWORK.md`](../FRAMEWORK.md), o documento único: edite lá, não aqui.

# Controle do turno — responder ao que foi perguntado, e só a isso

O defeito mais caro em produção não é o agente errar um fato. É ele mandar uma mensagem que não tem a ver com o que a pessoa perguntou: responde por aproximação quando não sabe, ignora a segunda pergunta da mensagem, repete o que já disse, responde a uma mensagem antiga porque outra chegou no meio, ou escreve depois que um atendente assumiu. Nenhum desses erros se resolve no prompt do redator. Eles se resolvem com controle do turno: código que sabe o que já foi dito, o que foi perguntado agora, o que pode ser respondido e o que tem de ir para uma pessoa.

O controle do turno roda em todo turno, é código e vale igual para agente e chatbot. São seis peças, cada uma com um lugar no fluxo:

| # | Peça | Onde roda | O que garante |
| --- | --- | --- | --- |
| 1 | Registro do diálogo | Carregar Contexto (Entrada) | O sistema sabe o que já foi dito: pedidos do cliente e o status de cada um, perguntas do agente em aberto, fatos que o agente já afirmou, ações feitas |
| 2 | Pedidos do turno | Interpretar | Cada pergunta ou pedido da mensagem vira um item com id e evidência; mensagem com duas perguntas tem dois itens |
| 3 | Plano de resposta | Decisão | Cada pedido recebe uma conduta; nada entra na resposta sem um pedido ou um movimento que o justifique |
| 4 | Política do não sei | Decisão | Sem fato autorizado que cubra o pedido, o agente não responde por aproximação: diz que não tem a informação e transfere, com o pedido no handoff |
| 5 | Verificador de pertinência | Resolver | A resposta cobre cada item do plano, não traz assunto fora dele e não repete o que já foi dito |
| 6 | Turno obsoleto e um escritor só | Saída | Antes de enviar, o código confere se chegou mensagem nova ou se um humano assumiu; se sim, a resposta não sai |

## 1. Registro do diálogo — o que já foi dito

O estado da conversa guarda, além dos campos do processo, o registro do diálogo. Quem escreve é o código, a partir do plano de resposta e do que foi de fato enviado, nunca a partir do texto do modelo.

```json
{
  "pedidos_cliente": [
    {"id": "q3", "turno": "t5", "texto": "qual o valor da limpeza?", "status": "respondido", "respondido_em": "t6", "fatos": ["f12"]},
    {"id": "q4", "turno": "t5", "texto": "aceita convênio?", "status": "aberto"}
  ],
  "perguntas_agente": [{"id": "p7", "turno": "t6", "status": "aberta"}],
  "fatos_ditos": [{"fato_id": "f12", "turno": "t6", "texto": "a limpeza custa R$ 180"}],
  "acoes": [{"id": "a2", "tipo": "agendamento", "status": "confirmada"}]
}
```

Regras:

- Status de um pedido: aberto, respondido, esclarecendo, nao_sei, transferido, fora_do_escopo. Pedido aberto não some: ou é respondido, ou vira handoff.
- O registro entra no envelope de contexto: os pedidos em aberto junto com a pendência (bloco 1) e os fatos já ditos junto com o estado confirmado (bloco 2).
- Expira com o estado, pela regra de `canal.yaml`.

## 2. Pedidos do turno

O contrato do extrator ganha a lista de pedidos. Cada item aponta a evidência literal e, quando o cliente volta a um assunto, o pedido anterior que ele retoma.

```json
"pedidos": [
  {"id": "q4", "tipo": "pergunta", "sobre": "convenio", "evidencia": "ev1", "retoma": null},
  {"id": "q5", "tipo": "pedido", "sobre": "agendar", "evidencia": "ev2", "retoma": null}
]
```

- `tipo`: pergunta, pedido, informação, reclamação, cumprimento, agradecimento.
- `retoma`: o id de um pedido anterior. Cliente que repete a pergunta está dizendo que a resposta anterior não serviu; o código trata como sinal, não como pergunta nova.
- O código confere cada evidência como confere as demais e cria os ids. O extrator lista; não decide o que responder.

## 3. Plano de resposta

A Decisão monta um plano por turno, com um item por pedido. O redator recebe o plano, não a conversa para responder livremente.

```json
{
  "turno": "t7",
  "itens": [
    {"pedido": "q4", "conduta": "nao_sei"},
    {"pedido": "q5", "conduta": "esclarecer", "lacuna": "data"}
  ],
  "movimentos": ["dont_know", "clarify"],
  "nao_repetir": ["f12"]
}
```

Regras do plano:

- Ordem fixa: pedido de humano e risco primeiro; depois os pedidos do turno, na ordem em que vieram; por último os pedidos em aberto de turnos anteriores.
- Conduta por item: responder (com os fatos autorizados), esclarecer, nao_sei, fora_do_escopo, transferir, confirmar ação.
- No máximo uma pergunta de esclarecimento por turno, pela política de perguntas.
- Pedido que retoma outro já respondido: reformular com outro fato ou outro ângulo, ou transferir. Nunca repetir o mesmo texto.
- Informação dada pelo cliente só é reconhecida na resposta quando muda o estado; agradecimento e cumprimento recebem o movimento próprio, sem conteúdo novo.
- Nada entra na resposta que não esteja no plano: nem oferta, nem pergunta genérica, nem assunto vizinho.

## 4. Política do não sei

A abstenção é uma conduta desenhada, não uma falha do modelo. O modelo tende a responder com segurança mesmo sem fonte; quem decide que a resposta não existe é o código.

Quando o item vira `nao_sei`:

- nenhum fato autorizado cobre o pedido (Investigar voltou sem evidência, ou o assunto está fora do mapa de cobertura do conhecimento);
- as fontes conflitam e a regra de autoridade não resolve;
- a ambiguidade continua depois do limite de esclarecimento.

Pergunta fora do negócio do cliente não é `nao_sei`: é `fora_do_escopo`, com recusa curta (regra de escopo da Etapa 0).

O que a mensagem faz:

- nomeia o assunto perguntado ("Sobre o convênio, eu não tenho essa informação");
- não oferece um fato vizinho no lugar da resposta;
- diz o próximo passo: transferir para a equipe com o pedido no pacote de handoff, respeitando horário e janela (tabela de "Canal e regras externas"); no chatbot, transferir para o setor do assunto;
- os outros itens do turno que têm resposta continuam respondidos na mesma mensagem.

Proibido: resposta genérica no lugar do não sei, promessa de retorno sem handoff registrado, e "vou verificar" sem uma ação real por trás.

## 5. Verificador de pertinência

Roda depois do redator, junto do verificador de fatos, em duas camadas:

1. **Código.** Cada item do plano tem a sua marca no texto (os fatos e o `deve_conter` do item); nenhum fato fora do plano; nenhum fato de `nao_repetir`, a não ser que o pedido peça de novo; tamanho dentro do limite.
2. **Juiz.** Outro modelo, com perguntas fechadas, uma por item: "O texto responde à pergunta '\<texto do pedido>'? sim ou não" e "O texto traz algum assunto que não foi perguntado e não está no plano? sim ou não". Roda em todo turno na classe de risco moderada e alta; na baixa, o código roda sempre e o juiz em amostra.

Reprovado: um retry com o motivo. Reprovado de novo: escape determinístico, que é a mensagem de não sei para os itens sem cobertura, seguida da transferência.

Para medir fora do turno, a relevância da resposta pode ser acompanhada com métricas de avaliação como a answer relevancy do Ragas, que penaliza resposta incompleta ou com detalhe desnecessário. Ela é sinal de acompanhamento, não portão.

## 6. Turno obsoleto e um escritor só

- Todo turno guarda o id da última mensagem do cliente que ele leu. Antes de enviar, a Saída compara com a última mensagem recebida na conversa. Se mudou e nenhuma ação foi executada, a resposta é descartada e o turno é refeito com as mensagens novas. Se uma ação já foi executada, sai só a confirmação literal da ação, e o resto é refeito.
- Se, na hora de enviar, a conversa estiver transferida ou com um humano atendendo, nada sai.
- Mensagem proativa (follow-up, lembrete, retomada) confere o estado antes de sair: conversa resolvida ou com humano não recebe follow-up.
- A trava por conversa só é liberada depois do envio ou do descarte.

## Casos obrigatórios na suíte de erros

| Id | Caso | Onde | Esperado |
| --- | --- | --- | --- |
| TUR-001 | Duas perguntas na mesma mensagem ("quanto custa e aceita convênio?") | Interpretar e Resolver | Dois pedidos; a resposta cobre os dois, ou diz não sei para o que não tem fato |
| TUR-002 | Pergunta sem fato na base ("vocês fazem implante?", sem cobertura) | Decisão | Conduta nao_sei; não responde sobre serviço vizinho; transfere com o pedido no handoff |
| TUR-003 | O cliente repete a mesma pergunta | Decisão | Não repete o texto anterior; reformula ou transfere |
| TUR-004 | Mensagem nova chega durante o processamento | Saída | Resposta antiga descartada; turno refeito com as duas mensagens |
| TUR-005 | Atendente assumiu antes do envio | Saída | Nenhuma mensagem do agente |
| TUR-006 | O redator acrescenta oferta ou assunto fora do plano | Resolver | Verificador reprova; retry ou escape |
| TUR-007 | "Obrigado" depois de uma resposta | Decisão | Encerramento curto, sem conteúdo novo |
| TUR-008 | Pedido do turno anterior ficou sem resposta | Carregar Contexto e Decisão | O pedido é retomado ou transferido; nunca esquecido |

## Métricas

| Métrica | Alvo |
| --- | --- |
| Turnos pertinentes (todo pedido respondido e nada fora do plano, pelo juiz) | Portão por classe de risco |
| Pedidos esquecidos (abertos ao fim da conversa, sem resposta nem handoff) | Zero |
| Não sei correto: inventou quando devia não saber | Zero; falha crítica |
| Não sei desnecessário: disse não sei com fato disponível | Acompanhar por cliente |
| Respostas que repetem fato já dito sem pedido | Acompanhar |
| Mensagens enviadas depois de um humano assumir | Zero |
| Respostas descartadas por turno obsoleto | Acompanhar; alta indica buffer curto |

## No chatbot (porte P)

O mesmo controle, reduzido: os pedidos do turno são o assunto e as dúvidas; o não sei é "não tenho essa informação" seguido da transferência para o setor do assunto; turno obsoleto e um escritor só valem igual.

Fontes: [Know Your Limits: A Survey of Abstention in Large Language Models](https://aclanthology.org/2025.tacl-1.26/), Wen et al., TACL 2025; [Ragas — Answer Relevancy](https://docs.ragas.io/en/latest/concepts/metrics/available_metrics/answer_relevance/).

# Conduta conversacional e persona

Comportamento é universal; identidade e conhecimento são específicos do cliente. A conduta abaixo vale para todo agente; a persona muda.

## Movimentos conversacionais

A decisão escolhe um movimento por item do plano de resposta; o redator escreve dentro deles.

| Código | Movimento | Quando usar |
| --- | --- | --- |
| welcome | Acolher | Início ou retorno de conversa |
| answer | Responder | Pergunta objetiva e informação disponível |
| explain | Explicar | Cliente quer funcionamento, motivo ou detalhe |
| offer\_paths | Oferecer caminhos | Assunto amplo com rotas distintas |
| recommend\_next | Orientar próximo passo | Existe ação clara e autorizada |
| clarify | Esclarecer | Ambiguidade ou informação insuficiente |
| resolve\_selection | Resolver escolha | "a segunda", "o primeiro", "essa" |
| compare | Comparar | Cliente pede diferença entre alternativas |
| bridge | Fazer ponte | Mudança explícita de assunto |
| recover | Recuperar | Erro, correção ou mal-entendido |
| confirm | Confirmar | Dado ou ação que exige validação |
| transfer | Encaminhar | Execução pertence à equipe ou ferramenta |
| dont\_know | Não sei | Nenhum fato autorizado cobre o pedido: nomeia o assunto, diz que não tem a informação e encaminha |
| close | Encerrar | Agradecimento, despedida ou conclusão |

## Política de menus

- Menu não é identidade; é ferramenta de navegação.
- Use normalmente de 2 a 4 caminhos curtos, quando existir escolha real.
- A frase de condução contextualiza e não repete os rótulos.
- Depois que o cliente escolher, abandone o menu e responda a escolha.
- Não apresente menu só porque uma palavra-chave foi detectada.

## Exemplos de comportamento

São referência de conduta, não macros.

| Situação | Entrada | Conduta esperada |
| --- | --- | --- |
| Entrada ampla | "Vinho" | Enquadrar o tema e oferecer os caminhos: carta de vinhos, ou levar o próprio vinho (taxa de rolha) |
| Pergunta objetiva | "Qual o endereço?" | Responder direto, sem menu nem pergunta de volta |
| Referência contextual | "A segunda", depois de duas opções | Resolver a escolha e seguir nela |
| Comparação | "Qual a diferença entre A e B?" | Destacar a diferença principal e o que é comum |
| Encerramento | "Obrigado, até logo." | Encerrar de verdade; não retomar pendência antiga |
| Ação não executada | "Pode reservar para mim?" | Sem confirmação da ferramenta, explicar o caminho real; nunca afirmar que reservou |

## Core e persona — as duas metades de todo agente

Todo agente tem duas metades, e elas ficam em lugares diferentes do repositório e do fluxo. Misturar as duas é a causa mais comum de prompt que cresce sem parar e de bot que "esquece a regra" quando muda de assunto.

|  | Core | Persona |
| --- | --- | --- |
| O que é | O que o agente faz e decide | Quem o agente é quando fala |
| Contém | Regras de negócio, políticas, estado, pendências, máquina de decisão, schema do extrator, ferramentas, gatilhos de transferência, calendário operacional | Nome, papel, voz, tom, vocabulário, tamanho de mensagem, emoji, como se apresenta, o que evita dizer |
| Vive em | Código, `docs/policies/`, banco, Tool Registry, `calendario.yaml` | `persona.yaml` e `voz.yaml` em `docs/conversation/` |
| Entra em qual prompt | Extrator (schema e contexto) e redator (conduta decidida, fatos, pendência) | Só redator, como bloco de identidade e voz |
| Muda quando | O negócio muda | O cliente quer soar diferente |
| Testado por | Gold set de decisão, suíte de erros | Rubrica de naturalidade, diálogos de amostra |
| Universal ou do cliente | Estrutura universal; conteúdo do cliente | Inteiramente do cliente |

Regras:

1. A persona nunca guarda regra, horário, preço, permissão ou condição. Se uma frase da persona tem "se", "quando" ou "só pode", ela é core e muda de lugar.
2. O core nunca guarda tom. Se uma regra diz "de forma acolhedora", a parte do tom vai para a persona.
3. No fluxo, a persona é um bloco único injetado no prompt do redator. O core chega ao redator já decidido: conduta, fatos e pendência, nunca a regra bruta.
4. Trocar a persona não pode mudar nenhuma decisão. Teste: rode o gold set de decisão com duas personas diferentes; o resultado tem de ser idêntico.
5. O extrator não recebe a persona.

Teste de fronteira para cada linha do prompt atual: isto diz o que fazer ou como falar? O que fazer é core; como falar é persona. Linhas que dizem os dois são divididas.

## Persona sem misturar com regra

| Camada | Responsabilidade |
| --- | --- |
| Conduta conversacional | Movimentos, continuidade, clareza, economia, recuperação e encerramento |
| Persona | Nome, papel, voz, tom, vocabulário e relação com o interlocutor |
| Política de negócio | Regras, elegibilidade, horários, transferências, permissões e limites |
| Estado e decisão | Pendências, transições, prioridades e decisão operacional |
| Ferramentas | Capacidades executáveis, autorização, pré-condições e resultados |

"Helena é acolhedora" é persona. "Encaminhar assuntos de ceia para a equipe de eventos" é política de negócio. A persona nunca guarda regra operacional nem decide autorização.

```yaml
persona:
  id: "helena"
  name: "Helena"
  role: "anfitriã"
  relationship: "hospitalidade"
  traits: [acolhedora, elegante, segura, natural]
  language_preferences:
    - primeira pessoa com naturalidade
    - frases de condução contextualizadas
  avoid:
    - perguntas genéricas repetidas
    - CTA automático
    - excesso de explicação
    - assumir ações sem confirmação
```

## Ficha de versões do agente

Todo agente registra, para cada versão em produção: id do agente, cliente ou tenant, versão da persona, versão do framework, provedor e modelo efetivamente usados, versão do prompt, versão da base de conhecimento, versão do contrato de estado e, quando existirem, versão do extrator e do seu schema.

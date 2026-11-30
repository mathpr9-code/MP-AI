> Parte do [framework MP-AI](../../README.md). Gerada de [`docs/FRAMEWORK.md`](../FRAMEWORK.md), o documento único: edite lá, não aqui.

# Conduta conversacional e persona

Comportamento é universal; identidade e conhecimento são específicos do cliente. A conduta abaixo vale para todo agente; a persona muda.

## Movimentos conversacionais

A decisão escolhe um movimento por turno; o redator escreve dentro dele.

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

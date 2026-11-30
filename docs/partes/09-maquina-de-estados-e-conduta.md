> Parte do [framework MP-AI](../../README.md). Gerada de [`docs/FRAMEWORK.md`](../FRAMEWORK.md), o documento único: edite lá, não aqui.

# Máquina de estados da conversa — o código é dono da posição

O extrator é um tradutor: transforma o que a pessoa escreveu em algo que o código entende, e não decide nada. Se a conversa depender dele para saber onde está, um erro de leitura leva a conversa para o lugar errado, e o agente responde algo que não tem a ver com a pergunta. Por isso quem manda na conversa é uma máquina de estados em código, que sabe a posição antes e depois do extrator e trata a saída dele como uma proposta que pode ser recusada.

## O caminho do turno

```txt
Carregar Contexto (código)
  → lê o estado: posição atual, pergunta aberta, o que é esperado agora
  → monta o schema deste estado: só os atos e campos que fazem sentido aqui

Caminho determinístico (código, sem LLM)
  → pergunta sim/não aberta e resposta "sim", "não", "ok": resolve por regra
  → opções numeradas e resposta "2", "a segunda": resolve por regra
  → CPF, data, hora, telefone, valor: parser
  → resolveu: o extrator não roda

Extrator (LLM, só traduz)
  → roda só quando o código não resolveu
  → devolve o que foi dito, preso ao schema do estado atual
  → não tem campo de próximo passo, de resposta nem de transferência

Validação contra o estado (código)
  → schema e citação literal conferidos
  → a saída vira um evento proposto: "confirmou", "informou a data", "perguntou o preço"
  → o evento só é aceito se for uma transição permitida a partir da posição atual
  → recusado: esclarecer ou reparo; a posição não muda

Decisão (código)
  → a posição nova vem da tabela de transições
  → a resposta vem da tabela de respostas por intenção: tem entrada, responde; não tem, diz "não sei" e transfere

Saída (código)
  → só os fatos da entrada da tabela
  → chegou mensagem nova ou um humano assumiu: não envia
```

## 1. A posição é um estado, não uma leitura

A posição é um enum fechado do processo do cliente, desenhado na Etapa 0 junto com o fluxo, e gravado pelo código a cada evento aceito.

```json
{
  "posicao": "aguardando_confirmacao",
  "pergunta_aberta": {"id": "p7", "sobre": "confirmar_horario", "tipo": "sim_nao", "opcoes": null},
  "ultima_resposta": {"intencao": "preco_limpeza", "turno": "t6", "fatos": ["f12"]},
  "humano_atendendo": false
}
```

A tabela de transições diz, para cada posição, que eventos são aceitos e para onde cada um leva. Evento fora da tabela é recusado.

| Posição | Evento aceito | Vai para | Qualquer outro evento |
| --- | --- | --- | --- |
| aguardando_confirmacao | confirmou | agendamento_confirmado | Mantém a posição; esclarece ou repara |
| aguardando_confirmacao | negou | coletando_horario | Mantém a posição |
| aguardando_confirmacao | perguntou (intenção da tabela) | aguardando_confirmacao, com a pergunta respondida e a confirmação ainda aberta | — |
| coletando_horario | informou data e hora válidas | aguardando_confirmacao | Mantém a posição |
| qualquer | pediu humano | transferida | — |

Regras:

- A posição só muda por evento aceito. Nenhum texto do modelo muda a posição diretamente.
- Mudança de assunto não apaga a pendência: a pergunta é respondida e a pergunta aberta continua aberta, como na regra do turno como par.
- A tabela de transições é desenhada no passo 0.7b, junto com o fluxo, e testada sem modelo (ver Desenho da máquina de estados, na Etapa 0).

## 2. O estado restringe o extrator

O bloco 7 do envelope (schema da tarefa) é montado a partir da posição. Aguardando confirmação, o schema oferece confirmar, negar, corrigir, perguntar e pedir humano; não oferece iniciar outro processo. Quanto menos opções o extrator tem, menos ele erra, e qualquer saída fora do schema é recusada pela validação.

## 3. O que é previsível não passa pelo LLM

Antes do extrator, o código tenta resolver por regra:

| Situação | Regra |
| --- | --- |
| Pergunta sim/não aberta e resposta curta ("sim", "não", "pode ser", "ok") | Lista fechada de formas por idioma e por cliente, resolvida contra a pergunta aberta |
| Opções numeradas e resposta "2", "a segunda", ou o texto exato da opção | Casamento com a lista de opções gravada na pergunta aberta |
| CPF, CNPJ, data, hora, telefone, valor | Parser com validação (dígito verificador, data futura, horário de funcionamento) |
| Botão ou lista interativa do WhatsApp | O id do botão é o evento; nenhum texto a interpretar |

Resolveu por regra: o evento vai direto para a validação, e o registro do turno anota que o extrator não rodou. Sempre que o canal permitir, perguntas fechadas usam botão ou lista, porque o id volta pronto.

## 4. Sei ou não sei é consulta a uma tabela

O mapa de cobertura do conhecimento vira a tabela de respostas por intenção, que o código consulta:

| Intenção | Resposta autorizada | Fonte |
| --- | --- | --- |
| preco_limpeza | f12: a limpeza custa R$ 180 | tabela de preços |
| convenio | sem entrada | — |
| implante | serviço não oferecido | lista de serviços |

- Tem entrada: a conduta é responder com aqueles fatos.
- Não tem entrada, ou o extrator devolveu `fora_da_lista`: a conduta é "não sei". A mensagem nomeia o assunto ("Sobre o convênio, eu não tenho essa informação"), não oferece um fato vizinho e transfere com o assunto no pacote de handoff, respeitando horário e janela.
- Pergunta fora do negócio do cliente: `fora_do_escopo`, com recusa curta.
- Mesma intenção já respondida no turno anterior: o código não repete o texto; usa outro fato da entrada, se houver, ou transfere.
- Proibido: resposta genérica no lugar do "não sei", e "vou verificar" sem uma ação real por trás.

## 5. A resposta só pode usar os fatos daquela entrada

O redator recebe só os fatos da entrada da tabela e a pergunta aberta que continua valendo. O verificador confere em código: todo fato citado pertence à entrada (ou à confirmação de uma ação deste turno), o que a entrada exige está presente, nada repete a resposta anterior para a mesma intenção, e o tamanho está no limite. Reprovado: um retry. Reprovado de novo: sai o "não sei" da intenção e a transferência.

Se o extrator leu a intenção errada, a resposta sai coerente com a intenção errada. Isso aparece no registro do turno e se corrige no extrator, pelo ciclo de erro, não dando mais decisões a ele. Um juiz pode medir em amostra se as respostas atendem às perguntas, como a métrica answer relevancy do Ragas; ele mede, não decide.

## 6. Turno obsoleto e um escritor só

- Todo turno guarda o id da última mensagem do cliente que leu. Antes de enviar, a Saída compara com a última recebida. Mudou e nenhuma ação foi executada: a resposta é descartada e o turno é refeito com as mensagens novas. Uma ação já foi executada: sai só a confirmação literal dela, e o resto é refeito.
- Conversa transferida ou com humano atendendo na hora do envio: nada sai.
- Mensagem proativa (follow-up, lembrete, retomada) confere o estado antes de sair.
- A trava por conversa só é liberada depois do envio ou do descarte.

## Casos obrigatórios na suíte de erros

| Id | Caso | Onde | Esperado |
| --- | --- | --- | --- |
| TUR-001 | Evento fora da tabela de transições (extrator lê "agendar" enquanto aguarda confirmação) | Validação | Evento recusado; posição não muda; esclarece |
| TUR-002 | "Sim" com pergunta sim/não aberta | Caminho determinístico | Resolvido por regra, sem chamar o extrator |
| TUR-003 | Intenção sem entrada na tabela ("aceita convênio?") | Decisão | "Não sei"; não responde assunto vizinho; transfere com o assunto no handoff |
| TUR-004 | Extrator devolve `fora_da_lista` | Decisão | "Não sei" e transferência; nada inventado |
| TUR-005 | Pergunta no meio de uma confirmação ("quanto custa?") | Decisão | Responde a pergunta; a confirmação continua aberta; posição mantida |
| TUR-006 | O redator usa um fato de outra intenção | Resolver | Verificador reprova; retry ou escape |
| TUR-007 | Mensagem nova chega durante o processamento | Saída | Resposta descartada; turno refeito |
| TUR-008 | Atendente assumiu antes do envio | Saída | Nenhuma mensagem do agente |

## Métricas

| Métrica | Alvo |
| --- | --- |
| Inventou quando a tabela não tinha resposta | Zero; falha crítica |
| Posição alterada sem evento aceito | Zero |
| Eventos recusados pela tabela de transições | Acompanhar; alta indica schema ou extrator a revisar |
| Turnos resolvidos pelo caminho determinístico | Acompanhar; quanto maior, menos dependência do extrator |
| "Não sei" com entrada disponível na tabela | Acompanhar por cliente |
| Resposta repetida para a mesma intenção | Zero |
| Mensagens enviadas depois de um humano assumir | Zero |
| Respostas descartadas por turno obsoleto | Acompanhar; alta indica buffer curto |

Fontes: [Know Your Limits: A Survey of Abstention in Large Language Models](https://aclanthology.org/2025.tacl-1.26/), Wen et al., TACL 2025; [Ragas — Answer Relevancy](https://docs.ragas.io/en/latest/concepts/metrics/available_metrics/answer_relevance/).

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

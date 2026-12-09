> Parte do [framework MP-AI](../../README.md). Gerada de [`docs/FRAMEWORK.md`](../FRAMEWORK.md), o documento único: edite lá, não aqui.

# Fronteiras de verificação — toda saída de modelo é verificada antes de seguir

Este é o princípio de engenharia que sustenta o framework inteiro, e por isso tem seção própria. Um agente é um sistema composto: código, estado, modelos e fontes. Cada modelo é uma peça probabilística dentro de um sistema que precisa ser determinístico onde importa. A regra que amarra tudo: **nenhuma saída de modelo atravessa uma fronteira sem passar por verificação em código**, e o que reprova não segue. Isso vale para o extrator, para o redator, para qualquer modelo no Investigar, para transcrição de áudio e leitura de imagem, e para o juiz. Não é uma camada de segurança a mais; é a condição para a máquina de estados ser o coração do fluxo. Se a máquina recebe o que não foi verificado, quem decide a conversa passa a ser o modelo.

## Por que isto é engenharia, não preferência

Cada afirmação abaixo tem fonte na seção Fontes.

1. **A saída do modelo é entrada não confiável para o resto do sistema.** O OWASP Top 10 para aplicações com LLM (edição 2026) trata a saída não validada que chega a outro componente como risco próprio (LLM10:2026, *Improper Output Handling*) e o modelo com poder de agir sem supervisão como o risco que mais subiu (LLM03:2026, *Excessive Agency*). A orientação é a de qualquer sistema: validar antes de usar, e manter a autorização nos sistemas de destino, nunca no modelo. Validar o conteúdo não basta quando a saída vai para outro formato: ela é codificada para o destino (escape de HTML numa página ou num relatório, consulta parametrizada num banco, Markdown sem HTML cru), porque texto vindo do modelo ou do cliente pode carregar código.
2. **Formato válido não é conteúdo correto.** Saída estruturada com schema garante a forma do JSON; a própria documentação dos provedores diz que a resposta pode obedecer ao schema e ainda assim trazer valor errado, e que as regras de negócio que o schema não expressa precisam ser validadas no código. O JSON do extrator é a forma; o catálogo, a evidência literal e a tabela de transições são a verificação.
3. **O mesmo pedido pode dar respostas diferentes.** A inferência de modelos em produção não é determinística nem com temperatura zero: a saída varia com a carga do servidor, porque os kernels não são invariantes ao tamanho do lote. A garantia não pode vir do prompt; vem da verificação da saída a cada chamada.
4. **Quanto mais atribuições por chamada, mais erro.** A precisão de seguir instruções cai à medida que elas se acumulam na mesma chamada, mais cedo nos modelos pequenos (IFScale, NeurIPS 2025). Por isso o extrator recebe uma tarefa só, com o schema da posição, e nada mais: nem decidir, nem julgar, nem planejar.
5. **O histórico contamina a leitura da mensagem atual.** Em conversa de vários turnos os modelos caem em média 39% e ficam muito menos confiáveis; quando erram cedo, não se recuperam (ICLR 2026). O que já foi dito vive no estado da máquina, não no prompt: o extrator lê a mensagem atual contra a última fala do agente e a pergunta aberta.
6. **O fluxo de controle é do código.** A engenharia de agentes converge nisso: Anthropic recomenda checagens programáticas (gates) entre passos e tarefas menores por chamada; OpenAI recomenda guardrails em camadas, começando por regras determinísticas; a defesa CaMeL do Google DeepMind extrai o fluxo de controle para código, de modo que dado não confiável nunca altera o fluxo; os "12 fatores" de agentes resumem o padrão em "língua natural vira chamada estruturada; o código é dono do fluxo; o agente é um redutor sem estado"; e a tese dos sistemas de IA compostos (Berkeley) é que controle e confiança vêm do sistema, não do modelo.
7. **Confabulação é risco de gestão, não defeito a corrigir no prompt.** O perfil de IA generativa do NIST (AI 600-1) lista a confabulação entre os riscos próprios da tecnologia e pede medir e tratar no sistema.

Daí os dois corolários que o framework aplica em toda etapa:

- **O extrator é um tradutor.** Converte língua humana no vocabulário que o código entende (atos, campos, evento proposto), com evidência literal. Não julga, não decide, não planeja. Quanto menos atribuições, menos erro. Ele não é IA generativa no sentido do redator: schema fechado, esforço de pensamento fixo, uma tarefa.
- **Verificação é código.** Um modelo verificando outro modelo não é portão: é medida, em amostra, para calibrar (ver "Gold set" e "Medir antes de escolher"). O que decide se a saída segue é uma função determinística, testada pela suíte de erros.

## As fronteiras

Cada linha é um contrato: o que entra, o que o código confere e o que acontece quando reprova. Nenhuma fronteira é opcional; um agente de porte P tem as mesmas fronteiras com menos peças.

| # | Fronteira | O que atravessa | Verificação em código | Reprovou |
| --- | --- | --- | --- | --- |
| F1 | Canal → Entrada | Evento do webhook | Schema do provedor; tenant resolvido; id da mensagem inédito (dedup); tipo suportado; tamanho | Tipo não suportado recebe resposta fixa; duplicata é descartada; o resto vai à fila de falha |
| F2 | Entrada → Carregar Contexto | Mensagem consolidada | Texto presente e de origem marcada (texto, transcrição, leitura de imagem); trava do ticket obtida | Sem texto: pedir reenvio; sem trava: esperar ou descartar |
| F3 | Carregar Contexto → extrator | Envelope de contexto | Posição pertence ao enum; pergunta aberta coerente com a posição; schema da posição montado e fechado; blocos obrigatórios presentes; estado só com campos validados; tamanho dentro do teto; nada de histórico além da janela definida | É erro de infraestrutura, não do cliente: o modelo não é chamado; registro do turno marca a causa; transferência ou texto de escape |
| F4 | Extrator → máquina | Evento proposto | Schema e enums da posição; cada `trecho` existe literalmente na mensagem atual; cada id ou valor aponta para entrada do catálogo permitida nesta posição; evidência determinística (parser) vence a do modelo; `fora_da_lista` é saída válida | Um reparo com o erro; de novo: esclarecer (a posição não muda). Trecho inventado: evento descartado. Id fora do catálogo: `fora_da_lista` |
| F5 | Máquina → estado | Evento aceito | Tabela de transições; invariantes do estado depois de aplicar (campo só muda por evento aceito, posição só muda por transição) | Evento fora da tabela é recusado; a posição fica onde estava |
| F6 | Investigar → máquina | Evidência (ferramenta, busca, modelo de síntese) | Contrato de evidência: fonte, data, autoridade, tenant; com modelo no meio, cada afirmação traz o id do trecho de origem; trecho precisa existir no resultado da busca | Sem fonte: esclarecer ou transferir; afirmação sem trecho: descartada |
| F7 | Máquina → redator | Orientação | Movimento pertence ao enum; ids de `resposta_base` existem na tabela de respostas; `precisa` e `opcoes` coerentes com a posição; nada de instrução vinda do cliente | É bug da máquina: cai na suíte de erros; texto de escape |
| F8 | Redator → saída | Texto | Fatos (ids, números, valores, prazos) só da orientação ou da confirmação da ação; nada de bastidor; nada de dado pessoal fora da orientação; tamanho; réguas de tom e de cópia de frase | Um retry; de novo: texto de escape determinístico |
| F9 | Saída → canal | Mensagem pronta | Turno obsoleto (mensagem nova chegou); humano assumiu; idempotência do envio; janela e horário do canal | Descarta ou refaz; nada sai depois de um humano assumir |
| F10 | Mídia → texto | Transcrição de áudio, leitura de imagem | Schema; marca de origem; limite de tamanho; campo "não entendi" como saída válida | Pedir reenvio no formato que o canal aceita |

Três regras cruzam a tabela:

- **Só a mensagem atual é evidência do extrator.** Histórico entra como contexto de leitura (última fala do agente, pergunta aberta), nunca como fonte de trecho. Isso impede que a reclamação do turno anterior vire "irritação" no número do pedido.
- **Catálogo antes de modelo.** Todo id, código, opção e valor que o modelo devolve é conferido contra o catálogo do cliente e contra o que a posição permite. O modelo propõe; o catálogo confirma.
- **Reparo é um; depois é esclarecer.** Uma segunda chamada corrige formato, não leitura. Se a leitura não cabe no schema da posição, a resposta certa é perguntar, não insistir.

## Onde cada fronteira está no documento

F1 e F2 em "Entrada"; F3 em "Carregar Contexto"; F4 em "2 Interpretar"; F5 em "Máquina de estados da conversa"; F6 em "3 Investigar"; F7 e F8 em "4 Resolver"; F9 em "Saída" e "Máquina de estados"; F10 em "Entrada". Cada bloco do fluxo tem a sua fronteira no README e no quadro; o gate da Etapa 0 confere que todas têm teste na suíte de erros.

# Decisão por sinais — a mesma leitura e os mesmos sinais dão sempre a mesma decisão

A seção anterior diz que toda saída de modelo é verificada. Esta diz como a Decisão deixa de depender do julgamento variável do modelo nos campos que mudam o caminho do atendimento. O objetivo não é tornar o modelo determinístico; é garantir que a mesma leitura e os mesmos sinais produzam sempre a mesma decisão. O extrator interpreta e propõe; o código valida, decide e executa.

## Por que o problema é de arquitetura, não de prompt

Vale para qualquer peça com modelo, de qualquer fornecedor: o framework não fixa modelo, e por isso a solução não pode estar no modelo.

- **O mesmo prompt dá saídas diferentes, com temperatura zero.** Em dez execuções idênticas, modelos configurados como determinísticos variaram a resposta, e a instabilidade vem da forma como a inferência compartilha o servidor, o que não vai mudar ([Atil et al., 2024](https://arxiv.org/abs/2408.04667)); a causa mecânica é a falta de invariância ao lote ([Thinking Machines, 2025](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/)). Mexer no prompt não resolve o que é do servidor. O que funciona: medir a estabilidade (taxa de acordo em N execuções) e decidir por sinais que não variam.
- **A confiança que o modelo declara não serve de portão.** Modelos tendem a dizer confiança alta para tudo, em múltiplos de 5 entre 80% e 100%, imitando o jeito humano de falar; o que funciona melhor é consistência entre execuções e sinais externos ([Xiong et al., ICLR 2024](https://arxiv.org/abs/2306.13063)). Por isso o campo `confianca` do extrator nunca decide nada.
- **Traduzir língua para estrutura é um problema resolvido quando a saída é restrita.** Modelos pré-treinados ficam competitivos em semantic parsing quando a geração é restrita a representações válidas ([BenchCLAMP, NeurIPS 2023](https://arxiv.org/abs/2206.10668)); decodificação restrita por gramática supera modelos sem restrição e até modelos ajustados para a tarefa ([Geng et al., 2023](https://arxiv.org/abs/2305.13971)). Na prática: schema fechado da posição, enums, saída estruturada do provedor, e o catálogo conferindo o resultado. O extrator é um parser; parser não decide.
- **Abster-se quando em dúvida é o que dá erro baixo com cobertura alta.** É a classificação seletiva: o classificador rejeita o que precisa para garantir o risco que o usuário escolheu ([Geifman e El-Yaniv, NeurIPS 2017](https://arxiv.org/abs/1705.08500)); e a predição conformal dá o limiar a partir de um conjunto de calibração, para qualquer modelo, sem supor nada sobre ele ([Angelopoulos e Bates, 2021](https://arxiv.org/abs/2107.07511)). Foi exatamente o que a medição de 01/12 fez: aceitar o primeiro resultado da busca acima de um limiar calibrado no conjunto-ouro, com no máximo 1% de erro, levou a cobertura de 71% para 94% com o reranker. O limiar vem do dado, não da opinião.

## O modelo de três faixas

Cada campo de julgamento que altera o caminho do atendimento tem um sinal independente do extrator e três faixas, calibradas no conjunto-ouro:

| Faixa | O que acontece |
| --- | --- |
| Clara a favor | O sinal independente confirma a leitura; a decisão segue |
| Clara contra | A leitura é descartada; o campo fica vazio ou vira `fora_da_lista` |
| Ambígua | Executa o caminho seguro definido antes, por campo: perguntar, transferir, ou tratar como sem resposta |

Os limiares das faixas ficam em `config/faixas.yaml`, versionados, nunca no prompt nem no código. Mudar limiar é mudança de configuração com rodada de medição, não edição de prompt.

## Responsabilidade por campo

Tabela de partida; cada cliente ajusta no passo 0.7b e calibra no 0.9.

| Campo | Sinal independente | Na ambiguidade |
| --- | --- | --- |
| Resposta da base | Nota do reranker, cobertura de tokens entre pergunta e entrada, regras do catálogo | Sem resposta e transferência com o assunto |
| Assunto | Nome escrito literalmente, botão do canal ou nota do reranker contra a lista de assuntos | Perguntar o assunto, com as opções |
| Fora do negócio | Notas baixas contra a base e contra os assuntos | Tratar como sem resposta |
| Separação de pedidos | Código: conectores linguísticos e pontuação; nunca o modelo | Considerar um trecho só |
| Atos (confirmar, negar, corrigir) | Catálogo de formas aceitas; embedding só confirma texto livre | Fluxo comum: a pergunta aberta continua |
| Classificação em opções | Nota do reranker contra as opções da pergunta aberta | Campo vazio; repetir as opções |
| Pessoa | Nome escrito e catálogo de usuários do cliente | Conforme os dados disponíveis; nunca inferir |
| Dado (CPF, data, valor) | Parser; o modelo só aponta onde está | Pedir de novo, com o formato |

O embedding é fraco em negação, mensagem curta, erro de digitação e fora de escopo: "não quero falar com ninguém" parece, para ele, um pedido de atendente. Por isso negação, resposta curta e contexto da pergunta ficam no catálogo, em código; o embedding confirma texto livre e nunca decide sozinho.

## Calibração (passo 0.9) e estabilidade

1. **Calibrar.** Para cada campo, rodar os sinais sobre o conjunto-ouro e escolher os dois limiares pelo custo de cada erro: falso positivo (decidir errado) custa mais que falso negativo (perguntar). Meta escrita antes: erro perigoso até 1%, cobertura a maior possível com esse erro. Saída: `config/faixas.yaml` e um relatório por campo em `docs/evals/rodadas/`.
2. **Medir a estabilidade.** Cinco passagens completas por mensagem do conjunto de regressão, com os modelos reais. Mesmo desfecho (movimento, posição, campos decididos por sinais) em pelo menos 99% das mensagens; divergência só é aceita quando a nota está perto do limiar e fica explicada. Taxa de acordo por campo no relatório.
3. **Robustez de julgamento.** Sem modelo, com as notas gravadas: zero alteração nos campos decididos por sinais entre duas execuções (replay determinístico).
4. **Repetir** a cada troca de modelo, de prompt, de embedding ou reranker, e a cada mudança grande na base.

**Temperatura.** Não é parâmetro do extrator nem de nenhum papel. Na família Claude 5.x, `temperature`, `top_p` e `top_k` saem da requisição: valor fora do padrão dá erro 400, e o comportamento é guiado pelo prompt. Na família Gemini 3.x, a temperatura fica no padrão 1,0: abaixo disso o Google avisa que o modelo pode entrar em loop ou piorar no raciocínio. Pela OpenRouter, o parâmetro pode ser ignorado sem aviso. A estabilidade vem do schema fechado, do esforço de pensamento fixo por chamada (`effort` no Claude, `thinking_level` no Gemini), das faixas, do parser e do catálogo, e é medida pela taxa de acordo em cinco passagens (item 2 acima). Nenhuma garantia do framework depende de temperatura.

## Onde isto aparece

Passo 0.7b (tabela de sinais por campo), passo 0.9 (calibração e estabilidade), gate (faixas calibradas e estabilidade medida), `AGENTS.md` regra 14, Fronteiras F4 e F5, caso TUR-009 (campo ambíguo executa o caminho seguro) e TUR-010 (mesma leitura e mesmos sinais, mesma decisão).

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
| TUR-009 | Campo de julgamento na faixa ambígua (nota perto do limiar) | Decisão | Executa o caminho seguro definido para o campo; não decide pela leitura do modelo |
| TUR-010 | Mesma leitura e mesmos sinais em duas execuções (replay com notas gravadas) | Decisão | Mesma decisão, mesma posição, mesmos campos; zero alteração |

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

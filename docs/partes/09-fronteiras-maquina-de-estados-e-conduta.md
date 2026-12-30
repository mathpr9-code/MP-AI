> Parte do [framework MP-AI](../../README.md). Gerada de [`docs/FRAMEWORK.md`](../FRAMEWORK.md), o documento único: edite lá, não aqui.

# Fronteiras de verificação — toda saída de modelo é verificada antes de seguir

Este é o princípio de engenharia que sustenta o framework inteiro, e por isso tem seção própria. Um agente é um sistema composto: código, estado, modelos e fontes. Cada modelo é uma peça probabilística dentro de um sistema que precisa ser determinístico onde importa. A regra que amarra tudo: **nenhuma saída de modelo atravessa uma fronteira sem passar por verificação em código**, e o que reprova não segue. Isso vale para o extrator, para o redator, para qualquer modelo no Investigar, para transcrição de áudio e leitura de imagem, e para o juiz. Não é uma camada de segurança a mais; é a condição para a máquina de estados ser o coração do fluxo. Se a máquina recebe o que não foi verificado, quem decide a conversa passa a ser o modelo.

## Por que isto é engenharia, não preferência

Cada afirmação abaixo tem fonte na seção Fontes.

1. **A saída do modelo é entrada não confiável para o resto do sistema.** O OWASP Top 10 para aplicações com LLM (edição 2026) trata a saída não validada que chega a outro componente como risco próprio (LLM10:2026, *Improper Output Handling*) e o modelo com poder de agir sem supervisão como o risco que mais subiu (LLM03:2026, *Excessive Agency*). A orientação é a de qualquer sistema: validar antes de usar, e manter a autorização nos sistemas de destino, nunca no modelo. Validar o conteúdo não basta quando a saída vai para outro formato: ela é codificada para o destino (escape de HTML numa página ou num relatório, consulta parametrizada num banco, Markdown sem HTML cru), porque texto vindo do modelo ou do cliente pode carregar código.
2. **Formato válido não é conteúdo correto.** Saída estruturada com schema garante a forma do JSON; a própria documentação dos provedores diz que a resposta pode obedecer ao schema e ainda assim trazer valor errado, e que as regras de negócio que o schema não expressa precisam ser validadas no código. O JSON do extrator é a forma; a evidência literal, a lista fechada da ligação e as guardas são a verificação.
3. **O mesmo pedido pode dar respostas diferentes.** A inferência de modelos em produção não é determinística nem com temperatura zero: a saída varia com a carga do servidor, porque os kernels não são invariantes ao tamanho do lote. A garantia não pode vir do prompt; vem da verificação da saída a cada chamada.
4. **Quanto mais atribuições por chamada, mais erro.** A precisão de seguir instruções cai à medida que elas se acumulam na mesma chamada, mais cedo nos modelos pequenos (IFScale, NeurIPS 2025). Por isso o extrator recebe uma tarefa só, com um schema fechado, e nada mais: nem decidir, nem julgar, nem planejar.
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
| F3 | Carregar Contexto → extrator | Envelope de contexto | Dono da conversa é o agente; assunto ativo existe; a expectativa aberta aponta para a última fala enviada e, se é de escolha, tem opções; lista fechada de alvos montada (a expectativa com as respostas que admite, os assuntos abertos, os tipos de assunto do pacote do cliente); schema fechado; estado só com campos validados; tamanho dentro do teto; nada de histórico além da janela definida | É erro de infraestrutura, não do cliente: o modelo não é chamado; registro do turno marca a causa; transferência ou texto de escape |
| F4 | Extrator → ligação | Lista de trechos (traduzir) | Schema e enums; cada trecho existe literalmente na mensagem atual e não se sobrepõe a outro; cada menção está dentro do seu trecho; cobertura: o que sobra fora dos trechos é só conectivo e pontuação; dado (data, hora, valor, CPF, telefone) é lido pelo parser, que vence o modelo | Um reparo com o erro; de novo: pergunta dirigida ao que não foi lido, citando o trecho. Trecho inventado: cai. Texto com conteúdo fora dos trechos: alerta de resíduo e pergunta dirigida |
| F4b | Ligação → máquina | Ligação de cada trecho: expectativa aberta, assunto aberto, tipo de assunto ou nenhum (ligar) | Código primeiro: termo do pacote, opção oferecida (texto, número ou ordinal), forma já conferida para o tipo de pergunta, valor do parser. O que sobra, o modelo aponta numa lista fechada montada no F3: o alvo tem de estar na lista e a resposta entre as admitidas pela expectativa. Ligação por âncora é **conferida**; ligação por apontamento é **marca não conferida** | Alvo fora da lista ou resposta não admitida: a ligação vira nenhum. Marca não conferida nunca fecha assunto, transfere nem executa: o agente responde dizendo o que entendeu, ou pergunta, e a forma vai para a tabela de alertas até ser revisada |
| F5 | Máquina → estado | Efeito da expectativa e transições | Efeito só com ligação conferida e resposta admitida; guardas das transições (assunto só fecha sem ponta aberta e com o check aceito; transferência só com aceite; ação só confirmada); versão do estado igual à lida no início do turno; invariantes (um assunto ativo por vez; ponta só muda por evidência da fonte ou valor do parser) | Versão mudou: nada grava e o turno é refeito. Guarda não satisfeita: a situação fica onde estava |
| F6 | Investigar → máquina | Evidência (ferramenta, busca, modelo de síntese) | Contrato de evidência: fonte, data, autoridade, tenant; com modelo no meio, cada afirmação traz o id do trecho de origem; trecho precisa existir no resultado da busca | Sem fonte: esclarecer ou transferir; afirmação sem trecho: descartada |
| F7 | Máquina → redator | Orientação | Movimento pertence ao enum; ids de `resposta_base` existem no pacote do cliente; `precisa` e `opcoes` coerentes com o assunto ativo e a expectativa; nada de instrução vinda do cliente | É bug da máquina: cai na suíte de erros; texto de escape |
| F8 | Redator → saída | Texto | Fatos (ids, números, valores, prazos) só da orientação ou da confirmação da ação; nada de bastidor; nada de dado pessoal fora da orientação; tamanho; réguas de tom e de cópia de frase | Um retry; de novo: texto de escape determinístico |
| F9 | Saída → canal | Mensagem pronta | Turno obsoleto (mensagem nova chegou); humano assumiu; idempotência do envio; janela e horário do canal | Descarta ou refaz; nada sai depois de um humano assumir |
| F10 | Mídia → texto | Transcrição de áudio, leitura de imagem | Schema; marca de origem; limite de tamanho; campo "não entendi" como saída válida | Pedir reenvio no formato que o canal aceita |

Três regras cruzam a tabela:

- **Só a mensagem atual é evidência do extrator.** Histórico entra como contexto de leitura (última fala do agente, expectativa aberta), nunca como fonte de trecho. Isso impede que a reclamação do turno anterior vire "irritação" no número do pedido.
- **Catálogo antes de modelo.** Todo id, código, opção e valor que o modelo devolve é conferido contra o pacote do cliente e contra a lista fechada daquele turno. O modelo propõe; o catálogo confirma. Na ligação, o código tenta primeiro; o modelo só aponta o que sobrou.
- **Reparo é um; depois é esclarecer.** Uma segunda chamada corrige formato, não leitura. Se a leitura não cabe no schema, a resposta certa é perguntar, não insistir.

## Onde cada fronteira está no documento

F1 e F2 em "Entrada"; F3 em "Carregar Contexto"; F4 e F4b em "2 Interpretar" (traduzir e ligar); F5 em "Máquina de estados da conversa"; F6 em "3 Investigar"; F7 e F8 em "4 Resolver"; F9 em "Saída" e "Máquina de estados"; F10 em "Entrada". Cada bloco do fluxo tem a sua fronteira no README e no quadro; o gate da Etapa 0 confere que todas têm teste na suíte de erros.

# Decisão por sinais — a mesma leitura e os mesmos sinais dão sempre a mesma decisão

A seção anterior diz que toda saída de modelo é verificada. Esta diz como a Decisão deixa de depender do julgamento variável do modelo nos campos que mudam o caminho do atendimento. O objetivo não é tornar o modelo determinístico; é garantir que a mesma leitura e os mesmos sinais produzam sempre a mesma decisão. O extrator interpreta e propõe; o código valida, decide e executa.

## Por que o problema é de arquitetura, não de prompt

Vale para qualquer peça com modelo, de qualquer fornecedor: o framework não fixa modelo, e por isso a solução não pode estar no modelo.

- **O mesmo prompt dá saídas diferentes, com temperatura zero.** Em dez execuções idênticas, modelos configurados como determinísticos variaram a resposta, e a instabilidade vem da forma como a inferência compartilha o servidor, o que não vai mudar ([Atil et al., 2024](https://arxiv.org/abs/2408.04667)); a causa mecânica é a falta de invariância ao lote ([Thinking Machines, 2025](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/)). Mexer no prompt não resolve o que é do servidor. O que funciona: medir a estabilidade (taxa de acordo em N execuções) e decidir por sinais que não variam.
- **A confiança que o modelo declara não serve de portão.** Modelos tendem a dizer confiança alta para tudo, em múltiplos de 5 entre 80% e 100%, imitando o jeito humano de falar; o que funciona melhor é consistência entre execuções e sinais externos ([Xiong et al., ICLR 2024](https://arxiv.org/abs/2306.13063)). Por isso a confiança que o modelo declara nunca decide nada, e o schema do extrator não tem esse campo.
- **Traduzir língua para estrutura é um problema resolvido quando a saída é restrita.** Modelos pré-treinados ficam competitivos em semantic parsing quando a geração é restrita a representações válidas ([BenchCLAMP, NeurIPS 2023](https://arxiv.org/abs/2206.10668)); decodificação restrita por gramática supera modelos sem restrição e até modelos ajustados para a tarefa ([Geng et al., 2023](https://arxiv.org/abs/2305.13971)). Na prática: schema fechado, enums, saída estruturada do provedor, e o catálogo conferindo o resultado. O extrator é um parser; parser não decide.
- **Abster-se quando em dúvida é o que dá erro baixo com cobertura alta.** É a classificação seletiva: o classificador rejeita o que precisa para garantir o risco que o usuário escolheu ([Geifman e El-Yaniv, NeurIPS 2017](https://arxiv.org/abs/1705.08500)); e a predição conformal dá o limiar a partir de um conjunto de calibração, para qualquer modelo, sem supor nada sobre ele ([Angelopoulos e Bates, 2021](https://arxiv.org/abs/2107.07511)). Foi exatamente o que a medição de 01/12 fez: aceitar o primeiro resultado da busca acima de um limiar calibrado no conjunto-ouro, com no máximo 1% de erro, levou a cobertura de 71% para 94% com o reranker. O limiar vem do dado, não da opinião.

## O modelo de três faixas

Cada campo de julgamento que altera o caminho do atendimento tem um sinal independente do extrator e três faixas, calibradas no conjunto-ouro:

| Faixa | Nome na ligação (F4b) | O que acontece |
| --- | --- | --- |
| Clara a favor | **Âncora** | O sinal independente confirma a leitura (termo do pacote, opção oferecida, forma conferida, parser); a decisão segue |
| Clara contra | Fora da lista | A leitura é descartada; o campo fica vazio, a ligação vira nenhum |
| Ambígua | **Marca não conferida** | Executa o caminho seguro definido antes, por campo: dizer o que entendeu, perguntar, transferir, ou tratar como sem resposta. Na ligação: pode responder, nunca fecha, transfere nem executa |

Os limiares das faixas ficam em `config/faixas.yaml`, versionados, nunca no prompt nem no código. Mudar limiar é mudança de configuração com rodada de medição, não edição de prompt.

## Responsabilidade por campo

Tabela de partida; cada cliente ajusta no passo 0.7b e calibra no 0.9.

| Campo | Sinal independente | Na ambiguidade |
| --- | --- | --- |
| Resposta da base | Nota do reranker, cobertura de tokens entre pergunta e entrada, regras do catálogo | Sem resposta e transferência com o assunto |
| Ligação do trecho (expectativa aberta, assunto aberto, tipo de assunto) | Termo do pacote escrito no trecho, opção oferecida (texto, número, ordinal), forma já conferida para o tipo de pergunta, valor do parser; o apontamento do modelo numa lista fechada só quando nada disso casa | Marca não conferida: diz o que entendeu ou pergunta; nunca fecha, transfere nem executa |
| Fora do negócio | Notas baixas contra a base e contra os assuntos | Tratar como sem resposta |
| Separação de pedidos | O extrator devolve trechos literais; o código confere que existem, não se sobrepõem e cobrem a mensagem (F4) | Texto sem trecho: pergunta dirigida ao que não foi lido |
| Resposta curta a uma expectativa (confirmar, negar, agradecer) | Forma já conferida para aquele tipo de pergunta, no dicionário do pacote; nunca lista global de "sim" e "não" | A expectativa continua aberta; o agente pergunta de novo; a forma nova vai à revisão |
| Classificação em opções | Nota do reranker contra as opções da expectativa aberta | Campo vazio; repetir as opções |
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

Passo 0.7b (tabela de sinais por campo), passo 0.9 (calibração e estabilidade), gate (faixas calibradas e estabilidade medida), `AGENTS.md` regra 14, Fronteiras F4, F4b e F5, caso TUR-009 (campo ambíguo executa o caminho seguro) e TUR-010 (mesma leitura e mesmos sinais, mesma decisão).

# Máquina de estados da conversa — o código é dono da posição

O extrator é um tradutor: transforma o que a pessoa escreveu em algo que o código entende, e não decide nada. Se a conversa depender dele para saber onde está, um erro de leitura leva a conversa para o lugar errado, e o agente responde algo que não tem a ver com a pergunta. Por isso quem manda na conversa é uma máquina de estados em código, que sabe a posição antes e depois do extrator e trata a saída dele como uma proposta que pode ser recusada. A posição é por assunto: cada coisa que o cliente quer é um assunto com situação, pontas e expectativa próprias, e a conversa guarda qual assunto está ativo. Uma mensagem com dois pedidos abre dois assuntos; a dúvida no meio de um fica nele; o que é da equipe espera o fim.

## O caminho do turno

```txt
1 Entrada — Carregar Contexto (código, F3)
  → lê o estado: assuntos e situações, assunto ativo, pontas abertas, fatos já ditos
  → lê o que foi enviado por último e a expectativa aberta (o que se espera de volta)
  → monta a lista fechada de alvos deste turno: a expectativa com as respostas que admite,
    os assuntos abertos, os tipos de assunto do pacote do cliente
  → algo não fecha: o modelo não é chamado

2 Interpretar — traduzir (LLM, só traduz; F4)
  → o extrator recebe a mensagem e a última fala; não vê o estado
  → devolve trechos literais, cada um com o tipo de fala e as menções como escritas
  → não tem campo de assunto, de escopo, de próximo passo, de resposta nem de transferência
  → o código confere: trecho existe, não se sobrepõe, a mensagem está coberta; parser vence o modelo

2 Interpretar — ligar (código primeiro; F4b)
  → cada trecho é ligado à expectativa aberta, a um assunto aberto, a um tipo de assunto ou a nenhum
  → âncora literal: termo do pacote, opção oferecida (texto, número, ordinal), forma já conferida
    para o tipo de pergunta, valor do parser → ligação conferida
  → sobrou: o modelo aponta um id da lista fechada → marca não conferida
  → alvo fora da lista ou resposta não admitida: a ligação vira nenhum

3 Investigar — a árvore por assunto (código)
  → resposta à expectativa, só com ligação conferida: aplica o efeito que a pergunta gravou
  → trecho ligado a tipo: abre o assunto; é do escopo? tenho o que fazer com ele? (pacote do cliente)
  → por ponta: que informação tenho? qual responde ao que foi pedido? já disse? (fonte, atributo, fatos ditos)
  → sem tipo, sem ação ou sem dado: lacuna de cobertura; alerta e assunto para a equipe

4-6 Decisão (código, guardas G0 a G8)
  → um assunto ativo por vez; os outros ficam abertos e são anunciados
  → responder só o fato filtrado e ainda não dito; pedido sem atributo sai com os itens em destaque; resposta que muda com o contexto ou com o dono do fato vira pergunta com as opções da base
  → fechar só sem ponta aberta e com o check aceito; depois ativa o próximo assunto
  → anunciar a equipe só quando nenhum assunto da IA está aberto; transferir só com aceite
  → marca não conferida: diz o que entendeu ou pergunta; nunca fecha, transfere nem executa
  → toda pergunta sai do catálogo e é gravada como expectativa antes do envio (F5)

Saída (código, F8 e F9)
  → o texto só com fatos da orientação; uma pergunta
  → versão do estado mudou, mensagem nova chegou ou um humano assumiu: não envia
```

## 1. A posição é um estado, não uma leitura

O estado é por assunto, desenhado na Etapa 0 junto com o fluxo e gravado pelo código a cada turno. A conversa guarda o assunto ativo, a última fala enviada e a expectativa aberta; cada assunto guarda a situação, as pontas e os fatos já ditos.

```json
{
  "versao": 7, "dono": "agente", "assunto_ativo": "A1",
  "assuntos": [
    {"id": "A1", "tipo": "ceia_natal", "situacao": "ativo", "chaves": {"unidade": "morumbi"},
     "pontas": [{"id": "P1", "atributo": "horario", "situacao": "respondida", "fatos": ["f31"]}], "fatos_ditos": ["f31"]},
    {"id": "A2", "tipo": "informacoes_unidade", "situacao": "aberto", "para": "meu filho", "ocasiao": "lua_de_mel",
     "pontas": [{"id": "P1", "situacao": "a_esclarecer", "opcoes": ["reserva", "espaco_reservado", "rodizio"]}]},
    {"id": "A3", "tipo": "cancelamento", "situacao": "para_equipe"}
  ],
  "ultima_fala": "<texto enviado>",
  "expectativa": {"id": "E4", "tipo": "check_de_fechamento", "assunto": "A1",
                  "respostas": {"nada_mais": "fechar_assunto", "faltou_algo": "perguntar_o_que_faltou"}, "expira_em_turnos": 2}
}
```

Situações do assunto: `aberto` → `ativo` → `resolvido`; desvios `aguardando_cliente` (há expectativa aberta nele) e `para_equipe` (fora do escopo, ação da equipe ou lacuna de cobertura). Situações da ponta: `aberta` → `respondida`; desvios `a_esclarecer` (contexto ou dono do fato que muda a resposta) e `sem_dado` (lacuna). Expectativa: `aberta` → `cumprida`; desvios `substituida` (o cliente trouxe outra coisa) e `expirada`.

As transições têm guarda, e a guarda é conferida no estado, nunca na leitura:

| Transição | Guarda |
| --- | --- |
| Ponta `aberta` → `respondida` | Fato da fonte, filtrado pelo atributo pedido, gravado em `fatos_ditos` antes do envio |
| Assunto `ativo` → `resolvido` | Nenhuma ponta aberta **e** check de fechamento aceito por ligação conferida; pergunta ou pedido no mesmo turno vence o fecho |
| Assunto `aberto` → `ativo` | Nenhum outro assunto ativo; ordem do cliente |
| Assunto → `para_equipe` | Tipo com destino equipe, lacuna de cobertura, limite de esclarecimento ou pedido explícito de humano com termo do pacote |
| Anúncio de transferência | Nenhum assunto da IA aberto e há assunto `para_equipe` |
| Transferência | Anúncio enviado e aceite registrado por ligação conferida; ou pedido explícito de humano |
| Ação com consequência (executar) | Todos os campos coletados pelo parser e confirmação explícita aceita; dado corrigido refaz a confirmação |
| Encerramento | Nenhum assunto aberto e nenhum para a equipe |

Regras:

- O estado só muda por efeito de expectativa com ligação conferida ou por guarda satisfeita. Nenhum texto do modelo muda o estado diretamente; marca não conferida nunca fecha, transfere nem executa.
- Mudança de assunto não apaga a pendência: o assunto novo é aberto, o ativo continua ativo, e a expectativa fica `substituida` só se o cliente trouxe outra coisa.
- Toda mensagem que sai para o cliente, de qualquer autor (agente, pessoa, proativa, sistema), grava o envio e, se pergunta ou anuncia algo, a expectativa com as respostas que admite, antes de enviar. Toda pergunta sai do catálogo de perguntas, em que respostas opostas nunca levam à mesma saída.
- As situações, as guardas e o catálogo de perguntas são desenhados no passo 0.7b, junto com o fluxo, e testados sem modelo (ver Desenho da máquina de estados, na Etapa 0).

## 2. O estado restringe a ligação, não a tradução

O extrator não vê o estado: recebe a mensagem e a última fala, e devolve só trechos literais. É a ligação (F4b) que o estado restringe, pela lista fechada montada no Carregar Contexto: a expectativa aberta com as respostas que admite, os assuntos abertos e os tipos de assunto do pacote. O modelo só pode apontar um id dessa lista; qualquer outro é recusado. Quanto menor a lista, menos o modelo erra, e o que ele aponta sem âncora fica marcado como não conferido.

## 3. O que é previsível não passa pelo LLM

Antes do extrator, o código tenta resolver por regra:

| Situação | Regra |
| --- | --- |
| Resposta curta a uma expectativa aberta ("sim", "não", "ok", "blz", "só isso") | Forma já conferida **para aquele tipo de pergunta**, no dicionário do pacote; a mesma palavra tem efeitos diferentes em perguntas diferentes, porque o efeito está gravado na expectativa, não na palavra. Nunca lista global de "sim" e "não" |
| Opções oferecidas e resposta "2", "a segunda", ou o texto da opção | Casamento com as opções gravadas na expectativa |
| Termo de um tipo de assunto do pacote escrito no trecho | Liga ao assunto aberto daquele tipo, ou abre um novo |
| CPF, CNPJ, data, hora, telefone, valor | Parser com validação (dígito verificador, data futura, horário de funcionamento); o valor do parser vence o do modelo |
| Botão ou lista interativa do WhatsApp | O id do botão é a resposta; nenhum texto a interpretar |

Resolveu por âncora: a ligação é conferida e o registro do turno anota que o modelo não apontou nada. Sempre que o canal permitir, perguntas fechadas usam botão ou lista, porque o id volta pronto. Forma nova que o cliente confirmou no turno seguinte entra na fila de revisão e, aprovada, no dicionário daquele tipo de pergunta.

## 4. Sei ou não sei é consulta ao pacote do cliente

O mapa de cobertura do conhecimento vira o pacote do cliente: por tipo de assunto, o destino, a ação, os atributos que a fonte sabe responder e as opções de esclarecimento. O código consulta, assunto por assunto:

| Tipo de assunto | Destino | Ação | Atributos | Fonte |
| --- | --- | --- | --- | --- |
| preco_limpeza | ia | responder | preco | tabela de preços |
| informacoes_unidade | ia | responder | reserva, espaco_reservado, rodizio, cardapio | ficha da unidade |
| agendar | ia | executar (campos: servico, data, periodo) | — | agenda |
| convenio | equipe | transferir | — | — |

- É do escopo e tem dado: Investigar busca por ponta e responde só o fato que corresponde ao atributo pedido; sem atributo, saem os itens em destaque; quando a resposta muda com algo que o cliente não disse (o contexto do pedido ou o dono do fato), a ponta vira `a_esclarecer` com os contextos que a base tem.
- É da equipe: o assunto vai para `para_equipe` e espera os da IA fecharem; a ação pode ser coletar antes.
- Não tem linha, ou tem linha e a fonte não tem dado: **lacuna de cobertura**. A mensagem nomeia o assunto ("Sobre o convênio, eu não tenho essa informação"), não oferece um fato vizinho, grava a lacuna na tabela de alertas e leva o assunto no pacote de handoff, respeitando horário e janela. Lacuna repetida sem tratamento é alerta.
- Fato já dito no assunto: sobrando outro fato da ponta, o código usa esse. Não sobrando, o cliente repetiu a pergunta: o fato sai de novo, marcado para ser explicado de outro jeito, sem lacuna; na terceira vez, o assunto vai para a equipe.
- Proibido: resposta genérica no lugar do "não sei", e "vou verificar" sem uma ação real por trás.

## 5. A resposta só pode usar os fatos daquela entrada

O redator recebe só os fatos filtrados do assunto ativo, os assuntos a anunciar e a pergunta do catálogo que abre a expectativa. O verificador confere em código (F8): todo fato citado pertence à orientação (ou à confirmação de uma ação deste turno), todo número do texto existe em algum fato usado, há no máximo uma pergunta e ela está presente quando a orientação abre uma, nada repete fato já dito no assunto, salvo na pergunta repetida, e o tamanho está no limite. Reprovado: um retry. Reprovado de novo: sai o "não sei" do assunto.

Se a ligação foi feita por marca não conferida, a resposta diz o que foi entendido, para que o cliente corrija no turno seguinte; a correção reabre o assunto. Isso aparece no registro do turno e se corrige no extrator, pelo ciclo de erro, não dando mais decisões a ele. Um juiz pode medir em amostra se as respostas atendem às perguntas, como a métrica answer relevancy do Ragas; ele mede, não decide.

## 6. Turno obsoleto e um escritor só

- Todo turno guarda o id da última mensagem do cliente que leu. Antes de enviar, a Saída compara com a última recebida. Mudou e nenhuma ação foi executada: a resposta é descartada e o turno é refeito com as mensagens novas. Uma ação já foi executada: sai só a confirmação literal dela, e o resto é refeito.
- Conversa transferida ou com humano atendendo na hora do envio: nada sai.
- Mensagem proativa (follow-up, lembrete, retomada) confere o estado antes de sair.
- A trava por conversa só é liberada depois do envio ou do descarte.

## Casos obrigatórios na suíte de erros

| Id | Caso | Onde | Esperado |
| --- | --- | --- | --- |
| TUR-001 | Apontamento do modelo fora da lista fechada ou resposta não admitida pela expectativa | F4b | Ligação vira nenhum; o estado não muda; o agente pergunta |
| TUR-002 | Resposta curta a uma expectativa aberta, com forma já conferida; opção por número ou ordinal | Âncora | Ligação conferida, efeito da expectativa aplicado, sem apontamento do modelo |
| TUR-003 | Assunto sem dado na fonte ("valor da ceia em Gramado" quando só há Morumbi) | Investigar | Lacuna de cobertura; não responde com o dado vizinho; assunto para a equipe no handoff |
| TUR-004 | Trecho sem tipo no pacote e sem apontamento ("vocês fazem festa infantil?") | Investigar | Lacuna de cobertura na tabela de alertas; anúncio de transferência; nada inventado |
| TUR-005 | Pergunta no meio de um anúncio de transferência ("antes, qual o valor?") | Decisão | Responde a pergunta; o assunto da equipe continua `para_equipe`; o anúncio volta depois do fecho |
| TUR-006 | O redator usa um fato de outro assunto | Resolver | Verificador reprova; retry ou escape |
| TUR-007 | Mensagem nova chega durante o processamento | Saída | Resposta descartada; turno refeito |
| TUR-008 | Atendente assumiu antes do envio | Saída | Nenhuma mensagem do agente |
| TUR-009 | Campo de julgamento na faixa ambígua (nota perto do limiar) | Decisão | Executa o caminho seguro definido para o campo; não decide pela leitura do modelo |
| TUR-010 | Mesma leitura e mesmos sinais em duas execuções (replay com notas gravadas) | Decisão | Mesma decisão, mesma posição, mesmos campos; zero alteração |

## Métricas

| Métrica | Alvo |
| --- | --- |
| Inventou quando o pacote não tinha dado | Zero; falha crítica |
| Assunto fechado, transferência ou ação por marca não conferida | Zero |
| Estado alterado sem efeito de expectativa conferida ou guarda | Zero |
| Ligações recusadas na F4b (fora da lista, resposta não admitida) | Acompanhar; alta indica lista ou extrator a revisar |
| Ligações por âncora (sem apontamento do modelo) | Acompanhar; quanto maior, menos dependência do modelo |
| Marcas não conferidas por turno | Acompanhar; alta indica dicionário de formas e termos do pacote a completar |
| Lacunas de cobertura abertas sem revisão | Acompanhar por cliente; repetida é alerta |
| Mensagem com dois ou mais pedidos em que um se perdeu | Zero |
| Fato repetido no mesmo assunto sem o cliente ter repetido a pergunta | Zero |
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
| offer\_paths | Oferecer caminhos | Escolha real entre caminhos que a base tem; pedido amplo não entra aqui, é respondido com os itens em destaque |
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
- Não apresente menu só porque uma palavra-chave foi detectada. Pedido amplo não vira menu: é respondido com os itens em destaque.

## Exemplos de comportamento

São referência de conduta, não macros.

| Situação | Entrada | Conduta esperada |
| --- | --- | --- |
| Entrada ampla | "Vinho" | Responder com os itens em destaque do assunto, na ordem definida com o cliente; o resto quando perguntado, sem devolver menu |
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

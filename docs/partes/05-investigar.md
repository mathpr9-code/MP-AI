> Parte do [framework MP-AI](../../README.md). Gerada de [`docs/FRAMEWORK.md`](../FRAMEWORK.md), o documento único: edite lá, não aqui.

# 3. Investigar — código mais recuperação

Investigar é mais amplo que RAG. A escolha começa pela pergunta "onde mora o fato?" e só chega em RAG quando o fato mora em texto grande demais para caber no contexto.

Em fluxo conhecido, o código decide a consulta por assunto: o tipo de assunto (pacote do cliente) diz a fonte e os atributos que ela sabe responder; a ponta diz o atributo pedido. O LLM só escolhe a consulta quando a sequência depende do resultado anterior, dentro de lista fechada de ferramentas e com limite de passos.

## A árvore por assunto

Investigar recebe do Interpretar os trechos ligados e, do estado, a agenda: o assunto ativo, os abertos, as pontas e os fatos já ditos. É código, e trabalha como uma árvore: abre um nó por assunto, uma ponta por coisa a resolver dentro dele, e vai marcando. Para cada assunto, nesta ordem:

| Pergunta | Contra o que confere | Se não |
| --- | --- | --- |
| É do meu escopo? | Pacote do cliente: o tipo de assunto tem destino `ia` | Ver a pergunta seguinte |
| Não sendo, tenho o que fazer com ele (coletar antes, transferir)? | Ação do tipo no pacote | **Lacuna de cobertura**: linha na tabela de alertas e assunto `para_equipe` |
| Que informações eu tenho sobre ele? | Fonte autorizada do tipo, lida pela visão do modelo de dados, com as chaves do assunto (unidade, por exemplo); cada fato com origem, contexto e validade; fato vencido não entra | Sem dado: lacuna de cobertura |
| Quais respondem ao que foi perguntado? | O atributo pedido no trecho contra o atributo do fato; fatos marcados para um contexto só saem quando o contexto é pedido | Sem atributo pedido: saem os itens em destaque, na ordem definida com o cliente, e o resto quando perguntado. Atributo pedido que a base não tem: a IA diz o que há do assunto, nomeia o que falta e o assunto vai `para_equipe` (lacuna de dado). Resposta que muda com algo que o cliente não disse, seja o contexto do pedido (adulto ou infantil), seja o dono do fato (a unidade, o vendedor): ponta `a_esclarecer`, com as opções que a base tem, uma pergunta por vez |
| Já respondi isso? | Fatos ditos do assunto | Sobra outro fato, usa. Não sobra: o cliente repetiu a pergunta, e provavelmente não entendeu a primeira explicação; o fato sai de novo, marcado para ser explicado de outro jeito, sem lacuna. Na terceira vez, o assunto vai `para_equipe` |
| O que falta neste assunto? | Pontas abertas | O assunto continua ativo; dúvida nova do cliente é ponta nova nele |

O Investigar pergunta à base o que existe sobre o assunto e cruza com o que o cliente pediu; não pergunta só se o dado pedido existe. Com parte do que foi pedido, a IA responde essa parte, diz o que não tem e transfere por causa do que falta. Nada é dito fora da base: condição de pagamento, quem avalia, o próximo passo oferecido e o resumo de como um serviço funciona só saem se forem fato cadastrado.

Regras:

- Só um assunto fica ativo; os demais ficam abertos, na ordem do cliente, e são anunciados. Dúvida no meio do assunto ativo vira ponta nele; os outros não mudam.
- A resposta à expectativa aberta é aplicada antes da árvore, só com ligação conferida: fechar assunto, abrir a ponta escolhida, preencher o campo coletado, aceitar a transferência ou a ação.
- Assunto com ação `coletar` ou `executar` tem uma ponta por campo; o valor só entra pelo parser, e um valor corrigido substitui o anterior e refaz a confirmação.
- Assunto do negócio sem tipo, sem ação ou sem dado é lacuna de cobertura: trecho literal, assunto mais próximo, cliente e turno vão para a tabela de alertas; um agente diário agrupa as repetidas e propõe o destino de cada grupo (dado novo, equipe, fora do negócio); uma pessoa aprova a entrada no pacote e o caso na suíte. Lacuna repetida sem tratamento é alerta.
- Nada do que a árvore marca vem do modelo: ponta só muda por fato da fonte ou valor do parser.

## Escada de escolha

Desça um degrau só quando o atual não atinge o alvo no gold set de recuperação.

| Degrau | Sinal na descoberta | Peça | O que custa |
| --- | --- | --- | --- |
| 0 | Regra simples e estável | Código, tabela de decisão ou configuração versionada, sem busca | Manter a regra atualizada |
| 1 | O fato é um registro atual: pedido, agenda, cadastro | INV1 — SQL ou API | Contrato da fonte, autorização, falha |
| 2 | Base de conhecimento pequena e estável | Base inteira no contexto, com cache | Tokens por chamada |
| 3 | Códigos, nomes e termos exatos | INV2 — lexical (BM25) | Não pega paráfrase |
| 4 | Mesma coisa dita de muitos jeitos | INV3 — vetorial | Vizinho semântico errado |
| 5 | Os dois sinais juntos | INV4 + INV5 — híbrida com reranking | Infraestrutura e parâmetros |
| 6 | Perguntas que cruzam relações ou pedem síntese do corpus | INV10 — GraphRAG | Indexação e manutenção caras |
| 7 | A próxima busca depende da anterior | INV7 — Agentic RAG | Variabilidade, latência, controle |

**CRAG e RAG em grafo de execução.** Corrective RAG (INV8) acrescenta um passo que avalia o que a busca trouxe e, se for ruim, reescreve a consulta ou vai a outra fonte antes de gerar. Isso é um laço com decisão, e por isso costuma ser implementado como grafo no LangGraph: nós para buscar, avaliar, reescrever e gerar, com aresta condicional entre eles. A documentação do LangGraph traz um tutorial de [RAG agêntico customizado](https://docs.langchain.com/oss/python/langgraph/agentic-rag.md) nesse formato. Não confundir: LangGraph é como o fluxo roda; CRAG, Self-RAG e Agentic RAG são o padrão de recuperação; GraphRAG é busca sobre grafo de conhecimento. O catálogo completo está abaixo.

## O que a evidência pública diz

- **Base pequena.** A Anthropic sugere colocar a base inteira no prompt, com cache, quando ela tem menos de cerca de 200 mil tokens ([Contextual Retrieval](https://www.anthropic.com/research/contextual-retrieval)).
- **Híbrida com reranking.** No benchmark deles, a falha de recuperação no top 20 caiu de 5,7% para 3,7% com embeddings contextualizados, 2,9% somando BM25 e 1,9% com reranking (mesma fonte). São domínios deles e medem recuperação, não a resposta final.
- **GraphRAG.** Avaliação controlada concluiu que RAG e GraphRAG são complementares, com RAG mais forte em pergunta factual e de detalhe ([Han et al., 2025](https://arxiv.org/abs/2502.11371v2), preprint). Grafo é peça para um tipo de pergunta, não nível de maturidade.

## Contrato de evidência

Cada resultado carrega: `fonte` e versão, tipo e autoridade da fonte, escopo de acesso, trecho ou registro, momento da consulta, validade e `status` (encontrado, insuficiente, conflito, desatualizado, sem acesso, indisponível). A evidência é por ponta: assunto, ponta, atributo, os fatos que respondem ao pedido e, à parte, os que ficaram fora do pedido (nunca vão ao redator); a situação da ponta ganha `a_esclarecer` (resposta que muda com algo que o cliente não disse: o contexto do pedido ou o dono do fato) e `sem_dado` (falta o dado pedido; quando há outros fatos do assunto, eles seguem junto para a resposta parcial). Resolver nunca recebe texto solto.

Governança das fontes: cada tipo de fato tem uma fonte com autoridade, um dono e uma regra de atualização. Divergência entre documento e sistema é registrada como conflito, não resolvida pelo modelo.

## Sintoma → alavanca em Investigar

Meça Investigar separado de Resolver: falha de busca, de leitura e de redação têm consertos diferentes.

| Sintoma | Onde mexer primeiro |
| --- | --- |
| A resposta existe na base e não veio | Recall: chunking, busca lexical, filtros de metadado |
| Veio trecho parecido de outro produto ou unidade | Filtro por metadado antes da busca; reranking |
| Veio o trecho certo e a resposta saiu errada | Não é Investigar: olhar Resolver |
| Dado desatualizado | Fonte errada: era sistema, não documento |

## Catálogo completo de investigação

| Padrão | Funcionamento | Quando considerar | Custos e limites |
| --- | --- | --- | --- |
| INV1 — Acesso direto SQL/API | Código consulta a fonte de verdade por contrato | Dados transacionais, estruturados e atualizados | Exige schema, autorização e tratamento de falhas |
| INV2 — Busca lexical/BM25 | Recupera por termos, expressões e relevância textual | Códigos, nomes, expressões exatas | Sinônimos e paráfrases escapam |
| INV3 — Busca vetorial | Recupera por similaridade semântica | Paráfrases, conceito, vocabulário variado | Traz itens próximos semanticamente, mas factualmente errados |
| INV4 — Busca híbrida | Combina lexical e vetorial, com fusão de ranking | Corpus com termos exatos e linguagem variada | Mais parâmetros, infraestrutura e avaliação |
| INV5 — Recuperação + reranking | Recupera candidatos e reordena com um segundo modelo | Recall bom, mas os primeiros resultados não são os melhores | Custo e latência adicionais |
| INV6 — RAG tradicional (2 passos) | Recupera antes e gera depois, em sequência conhecida | FAQ, políticas, manuais, perguntas recorrentes | Rígido para consultas de múltiplas etapas |
| INV7 — Agentic RAG | Um agente planeja, escolhe ferramentas, repete buscas e decide quando parar | Investigação aberta, fontes heterogêneas, perguntas compostas | Variabilidade, latência, custo e dificuldade de controle |
| INV8 — Corrective RAG | Avalia a qualidade da recuperação e aciona correção ou fontes alternativas | Fontes incompletas, recuperação instável | O avaliador pode errar; o fallback precisa de política |
| INV9 — Self-RAG | Modelo aprende a decidir quando recuperar e a criticar evidências | Cenários com modelo treinado para isso | Não é só um prompt; envolve modelo e avaliação específicos |
| INV10 — GraphRAG | Usa entidades, relações e comunidades de um grafo | Relações entre entidades, perguntas multi-hop, síntese global | Indexação e manutenção caras; nem toda pergunta precisa de grafo |
| INV11 — Multi-query e decomposição | Reescreve ou divide a consulta em buscas menores | Pergunta composta, linguagem vaga, várias facetas | Amplia ruído e multiplica chamadas |
| INV12 — Memória conversacional | Recupera turnos, sessões e evidências históricas | Preferências, compromissos, continuidade entre sessões | Exige temporalidade, atualização e preservação de origem |

## Fichas das peças de RAG

Uma ficha por peça, no mesmo formato: o que é, por que existe, para que serve, quando não usar, o que exige e como medir. A linha "experiência registrada" guarda o que já foi observado na prática e é atualizada a cada projeto; não é regra.

### RAG tradicional em dois passos (INV6)

- **O que é:** uma busca vetorial, os trechos mais parecidos vão para o prompt, o modelo responde.
- **Por que existe:** é a forma mais simples de dar ao modelo um conhecimento que não cabe no prompt.
- **Para que serve:** base única, perguntas diretas, vocabulário do cliente igual ao dos documentos.
- **Quando não usar:** termos exatos (códigos, nomes de produto), perguntas compostas, base com itens parecidos entre si.
- **O que exige:** índice vetorial e estratégia de chunking.
- **Como medir:** recall no top k no gold set de recuperação.
- **Experiência registrada:** só se sustentou em fluxo muito simples. Antes dela, testar a base inteira no contexto.

### RAG híbrido com reranking (INV4 + INV5)

- **O que é:** busca por palavra exata e busca semântica rodam juntas, os resultados são fundidos e um segundo modelo reordena.
- **Por que existe:** a vetorial perde códigos e nomes; a lexical perde paráfrases. Juntas, uma cobre a falha da outra.
- **Para que serve:** catálogo, tabela de preços, manuais, qualquer base com identificadores e linguagem variada. É o candidato padrão quando existe RAG.
- **Quando não usar:** base pequena que cabe no contexto; dado que mora em sistema e muda todo dia.
- **O que exige:** dois índices, fusão de ranking, filtro por metadado, reranker.
- **Como medir:** recall no top k com e sem cada componente, para saber qual deles está pagando o custo.
- **Experiência registrada:** é a peça mais usada até aqui.

### Corrective RAG (INV8)

- **O que é:** depois da busca, um passo avalia se o que veio responde à pergunta. Se não, reescreve a consulta, busca de novo ou vai a outra fonte, e só então gera.
- **Por que existe:** o RAG simples responde com o que veio, mesmo quando veio lixo.
- **Para que serve:** base incompleta ou irregular, em que "não encontrei" precisa ser reconhecido e tratado, em vez de virar resposta inventada.
- **Quando não usar:** quando a busca já atinge o alvo; o passo de avaliação custa uma chamada e tempo.
- **O que exige:** orquestração com laço e teto de tentativas, por isso costuma ser um grafo no LangGraph; um avaliador com critério claro; política para quando nada serve (esclarecer ou transferir).
- **Como medir:** acerto do avaliador contra rótulo humano; taxa de "insuficiente" correta; tentativas por consulta.
- **Experiência registrada:** implementado em LangGraph, é uma das peças em uso recente.

### RAG adaptativo

- **O que é:** um roteador decide, por pergunta, o caminho: sem busca, busca simples ou busca com correção.
- **Por que existe:** nem toda pergunta precisa do caminho mais caro.
- **Para que serve:** volume alto com mistura de perguntas fáceis e difíceis.
- **Quando não usar:** quando o tipo de assunto já sai da ligação e o pacote do cliente diz a fonte de cada tipo: o roteamento é código.
- **O que exige:** classificador ou regra de roteamento e a medição dele.
- **Como medir:** acerto do roteamento; custo médio por consulta.

### Agentic RAG (INV7)

- **O que é:** um agente com ferramentas de busca decide o que consultar, em que ordem e quando parar.
- **Por que existe:** algumas perguntas só se respondem cruzando fontes, e a segunda busca depende da primeira.
- **Para que serve:** investigação aberta sobre fontes heterogêneas.
- **Quando não usar:** atendimento com latência curta e caminho conhecido; a variabilidade dificulta teste e regressão.
- **O que exige:** lista fechada de ferramentas, teto de passos, trace por passo.
- **Como medir:** acerto de ferramenta e argumentos, número de passos, custo por tarefa concluída.
- **Experiência registrada:** nunca usado; entra como candidato só quando CRAG não cobrir o caso.

### Self-RAG (INV9)

- **O que é:** o próprio modelo decide quando buscar e critica o que recuperou e o que gerou.
- **Por que existe:** reduzir busca desnecessária e resposta sem suporte.
- **Quando não usar:** na forma original depende de modelo treinado para isso. Como grafo com passos de autoavaliação, fica próximo do CRAG; escolha o CRAG, que é mais simples de testar.

### GraphRAG (INV10)

- **O que é:** a base vira um grafo de entidades e relações, com resumos por agrupamento; a busca percorre o grafo.
- **Por que existe:** busca por trecho não responde "como A se relaciona com B" nem "quais são os temas deste acervo".
- **Para que serve:** perguntas de múltiplos saltos, relações entre entidades, síntese de acervo grande.
- **Quando não usar:** pergunta factual de detalhe, base pequena, conteúdo que muda toda semana (reindexar é caro).
- **O que exige:** extração de entidades na indexação, armazenamento do grafo, rotina de atualização.
- **Como medir:** acerto em perguntas relacionais contra o híbrido, no mesmo conjunto; custo de indexação.
- **Experiência registrada:** bem avaliado nos projetos em que entrou.

### Como as peças se combinam

As fichas não são exclusivas. O híbrido é a busca; o CRAG é o controle em volta da busca; o grafo é outra fonte que o CRAG pode acionar. Uma montagem comum: híbrido com reranking como busca principal, CRAG avaliando o resultado, e "insuficiente" levando a Esclarecer ou Transferir.

Sobre o LangGraph: o índice atual da documentação lista um tutorial de RAG agêntico customizado. Tutoriais específicos de CRAG, Self-RAG e RAG adaptativo existiam na documentação anterior; confirme se continuam publicados antes de citar o link em um projeto.

### Técnicas que compõem os padrões

- Reescrita e normalização da consulta
- Multi-query e decomposição por subpergunta
- Filtro de metadados por tenant, categoria, validade, idioma e autoridade
- HyDE ou expansão semântica, quando provar ganho no domínio
- BM25 mais busca densa com Reciprocal Rank Fusion
- Reranker cross-encoder ou LLM
- Deduplicação e diversidade de fontes
- Citação de trechos e ids de fonte
- Filtro de atualidade e validade para dados temporais
- Cache com invalidação e escopo explícitos
- Fallback entre fontes aprovadas e registro de indisponibilidade

## Modelos de embedding e reranker

Revisão de 09/12/2026. O RAG tem modelos próprios, que não são os dois modelos de texto do framework e que passam pela mesma regra: rodada em `medir_rag.py` antes de entrar. A OpenAI fica aqui, nos embeddings; a Anthropic não tem embedding próprio e indica a Voyage. Preços em US\$ por milhão de tokens de entrada, conferidos em 09/12/2026; "terceiro" marca o que veio de listagem e não da página do provedor.

| Embedding | Provedor | Contexto | Dimensões | Preço | O que pesa |
| --- | --- | --- | --- | --- | --- |
| `text-embedding-3-small` | OpenAI | 8.192 | 1.536, ajustável por `dimensions` | 0,02 | O mais barato; MIRACL multilíngue 44,0 (terceiro). Chegou a aparecer numa lista de descontinuação da OpenAI e saiu dela: acompanhar |
| `text-embedding-3-large` | OpenAI | 8.192 | 3.072, reduzir para 1.536 ou guardar como `halfvec` | 0,13 | MIRACL multilíngue 54,9 (terceiro): bem melhor fora do inglês |
| `gemini-embedding-001` | Google | 2.048 | 3.072; MRL em 1.536 ou 768 | 0,15 (0,075 no Batch) | `task_type` assimétrico (`RETRIEVAL_DOCUMENT` na ingestão, `RETRIEVAL_QUERY` na busca); abaixo de 3.072 dimensões o vetor vem sem normalização L2 e o código normaliza |
| `voyage-4` | Voyage AI, indicada pela Anthropic | 32 mil | 1.024 (256 a 2.048) | 0,06 (terceiro) | Multilíngue; a família tem `voyage-4-large` (qualidade) e `voyage-4-lite` (custo) |

| Reranker | Idiomas | Contexto por documento | Cobrança | O que pesa |
| --- | --- | --- | --- | --- |
| Cohere Rerank 4 Pro e 4 Fast | Mais de 100 | 32 mil tokens | Por busca (uma consulta com até 100 documentos) | Favorito: já ganhou num projeto anterior. Desde 01/08/2026 os pedidos ao `rerank-3.5` são atendidos pelo 4 Fast |
| Cohere Rerank 5 Pro e 5 Fast | Multilíngue | 32 mil tokens | Conferir na Cohere | Geração de novembro de 2026; medir contra o 4 |
| Voyage `rerank-2.5` e `rerank-2.5-lite` | Multilíngue | 32 mil tokens | 0,05 e 0,02 por milhão de tokens (terceiro) | Aceitam instrução em linguagem natural para orientar a relevância |
| Vertex AI Ranking | Multilíngue | — | Página do Google | Opção do ecossistema Google (`semantic-ranker-default-004`) |

Regras:

- Uma coluna por modelo no pgvector durante a rodada (`emb_te3s`, `emb_gemini768`, `emb_voyage4`), para medir os candidatos sobre os mesmos trechos sem refazer a ingestão. Trocar de embedding depois obriga a reindexar tudo: os espaços vetoriais não se misturam.
- O índice HNSW padrão do pgvector vai até 2.000 dimensões. Acima disso, reduzir a dimensão (MRL ou `dimensions`) ou usar `halfvec`.
- Medir em camadas: só a busca (Recall@5, MRR), depois com contextual retrieval, depois com reranker. Cada camada fica só se ganhar.
- Contextual retrieval: o modelo de texto escreve de 50 a 100 tokens de contexto para cada trecho, com o documento inteiro em cache, e o contexto vai para o embedding e para o índice lexical. O documento passa pelo mascaramento antes. É chamada de modelo e tem verificação em código como as outras (tamanho, nenhum dado pessoal, nenhuma afirmação fora do documento), e a saída do reranker também (ids devolvidos existem entre os candidatos, nota no intervalo).
- A retenção de cada provedor de embedding e de rerank é conferida em contrato, não em listagem.

O exemplo real de 01/12/2026, em "Medir antes de escolher", é uma rodada desse tipo.

## Perguntas para escolher o padrão

1. A informação existe em documento, banco, API ou mais de uma fonte?
2. A consulta exige exatidão de identificador ou compreensão semântica?
3. A pergunta é local, multi-hop ou global em relação ao corpus?
4. A resposta depende de relações explícitas?
5. O corpus muda com que frequência?
6. Há exigência de citar a fonte?
7. A falha de recall é pior ou menos danosa que um falso positivo?
8. Qual custo de indexação, manutenção e latência é aceitável?
9. É possível medir a recuperação separadamente da resposta?

RAG não é uma escala de maturidade: GraphRAG não é "melhor que" híbrido, Agentic RAG não é necessariamente melhor que o pipeline de dois passos. O melhor padrão é o mais simples que atende ao conjunto de perguntas com qualidade, custo, governança e manutenção aceitáveis.

## Dimensões de avaliação de Investigar

| Dimensão | Métrica ou checagem |
| --- | --- |
| Recall da fonte | A evidência correta foi recuperada? |
| Precisão e relevância | Os resultados recuperados são pertinentes? |
| Ranking | As evidências mais úteis aparecem primeiro? |
| Cobertura | As subperguntas e os fatos necessários foram cobertos? |
| Atualidade | O resultado estava vigente no momento da consulta? |
| Proveniência | O resultado é rastreável à fonte certa? |
| Permissão | O sistema respeitou escopo e autorização? |
| Conflito | Divergências foram detectadas e representadas? |
| Uso da evidência | Resolver realmente utilizou a evidência recuperada? |
| Situação da ponta | A ponta foi marcada certo: encontrado, a esclarecer, sem dado? (acurácia por ponta no gold set) |
| Filtro pelo pedido | Algum fato fora do pedido vazou para a resposta? (alvo zero) |
| Lacuna de cobertura | Assunto sem tipo ou sem dado foi detectado quando devia, e nunca respondido por aproximação |
| Custo e latência | Qual o custo por consulta e por tarefa concluída? |

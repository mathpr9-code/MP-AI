> Parte do [framework MP-AI](../../README.md). Gerada de [`docs/FRAMEWORK.md`](../FRAMEWORK.md), o documento único: edite lá, não aqui.

# Etapa 0 — Setup, dados, arquitetura e gate

> 🔒 Etapa obrigatória. Nenhum prompt, modelo ou fluxo é criado antes de quatro trabalhos estarem feitos: instalar as skills e o setup, mapear os dados, desenhar a arquitetura e passar no gate.

| Trabalho | O que entrega | Onde fica registrado |
| --- | --- | --- |
| Instalar skills e setup | Repositório pronto para trabalhar com agente de código, com regras e procedimentos carregados | `AGENTS.md` importado pelo `CLAUDE.md`, `.claude/rules/`, `docs/agents/`, pasta de skills |
| Mapear os dados | Inventário de fontes e sistemas, mais leitura de conversas reais | `docs/sources/`, `CONTEXT.md`, gold set v0 |
| Desenhar a arquitetura | Canvas com uma peça por etapa, como hipótese com métrica | `docs/architecture/` e ADRs |
| Gate | Revisão e aceite antes do primeiro código | `docs/plans/` |

Toda decisão, regra, limite e plano fica em arquivo. Conversa de chat e memória informal não contam como registro.

## Ordem de construção do agente

Revisão de 26/11/2026. A implementação é consequência do desenho, nunca o momento em que se descobre o que construir. Todo agente é construído em seis passos, nesta ordem. Não confundir com as seis etapas do turno (Entrada, Interpretar, Investigar, Resolver, Esclarecer, Transferir): as etapas dizem o que o agente faz a cada mensagem; os passos dizem em que ordem nós o construímos.

| Passo | O que acontece | Saída | Onde está neste documento |
| --- | --- | --- | --- |
| 1. Entender | Cliente, negócio, processos, público, problema | Documento de entendimento e definição do problema | Roteiro de descoberta; Casos de uso |
| 2. Definir | Regras, responsabilidades, limites, comportamento e voz | Documento de regras; guia de voz v0 | Ficha por capacidade; Construção conversacional |
| 3. Desenhar | Arquitetura completa, com todas as ligações entre componentes | Canvas, fluxo conversacional, arquitetura do extrator, dados e estados | Porte, Canvas, Carregar Contexto |
| 4. Validar o desenho | Teste de mesa com conversas de exemplo e checklist de perguntas | Desenho aprovado, lacunas fechadas | Validação do desenho |
| 5. Implementar | Uma etapa por vez, cada uma com o seu contrato | Código e testes por etapa | Contrato por etapa; Partes C e D |
| 6. Testar e evoluir | Evals, shadow, produção, erro vira caso | Versões promovidas pelo portão | Evals, Deploy, Monitoramento, Otimização |

Os passos 1 a 4 são a Etapa 0. Nada do passo 5 começa antes do gate.

## Entregáveis obrigatórios da Etapa 0

| # | Entregável | Arquivo | Conteúdo mínimo | Quem valida |
| --- | --- | --- | --- | --- |
| 1 | Entendimento do cliente | `PRODUCT.md` (seção cliente) e `CONTEXT.md` (glossário) | Negócio, operação, produtos, processos de atendimento, linguagem, sistemas, restrições | Cliente |
| 2 | Problema e objetivos | `PRODUCT.md` (ficha do caso de uso) | Problema, objetivo mensurável, linha de base, o que fica fora do escopo | Cliente |
| 3 | Regras do agente | `docs/policies/` | Regras de negócio, operacionais e de comportamento; para cada regra, quem decide: código ou LLM | Cliente e Matheus |
| 4 | Arquitetura do agente | `docs/architecture/diagrams/canvas-agente.excalidraw.json` e ADRs | Componentes, responsabilidades, integrações, dependências, porte | Matheus |
| 5 | Fluxo conversacional | `docs/conversation/fluxo.md`, `docs/conversation/canal.yaml` e `docs/conversation/respostas.yaml` | Como começa, desenvolve, trata exceção, transfere e termina; movimentos por situação; conexão, janela, horário, encerramento, expiração e retenção | Cliente |
| 6 | Arquitetura do extrator | `docs/architecture/extrator.md` | Blocos do envelope de contexto, schema da tradução (o mesmo em toda posição), regras do caminho determinístico, validações do código, registro do turno | Matheus |
| 7 | Dados e estados | `docs/architecture/dados-estados.md` | O que é consultado, extraído, gravado e atualizado; estado por assunto, guardas e pacote do cliente; modelo de dados (`docs/data/modelo.md`) com dono e responsável por tabela, leitura da IA, itens em destaque e os testes de alcance e de restrições verdes | Matheus |
| 8 | Plano de implementação | `docs/plans/plano.md` e `docs/stages/` | Ordem das etapas, dependências, contrato de cada etapa | Matheus |
| 9 | Plano de testes | `docs/evals/plano-de-testes.md` | Suíte por etapa, gold set v0, diálogos de amostra, simulação, critérios de aceite | Matheus |

Apoio: a descoberta usa `/grill-me` ou `/grill-with-docs` das skills do Matt Pocock, e o glossário do cliente vive no `CONTEXT.md`. Textos, definições de termos e conteúdo da base de conhecimento saem desse processo, não de preenchimento informal.

## Validação do desenho — teste de mesa

Antes do gate, o desenho é executado no papel. Escolha no mínimo seis conversas, reais ou escritas com o cliente:

1. Caminho feliz do processo principal.
2. Resposta curta que depende da pergunta anterior ("sim", "amanhã", "pode ser").
3. Correção de um dado já informado.
4. Pedido fora do horário, com transferência.
5. Assunto fora do escopo.
6. Pedido sem tipo no pacote do cliente, ou tipo sem dado: lacuna de cobertura, com aviso honesto e equipe.

Para cada turno de cada conversa, escreva: a agenda antes do turno (assuntos, situações, expectativa aberta), o que o Carregar Contexto entrega, os trechos que o extrator deve devolver, a ligação de cada trecho (âncora ou marca não conferida) e o efeito da expectativa, o que a árvore por assunto responde, a guarda que decide, a agenda depois, qual movimento sai e qual é a fala. Toda vez que faltar um dado, uma regra ou uma ligação entre componentes, o desenho volta para correção. O teste de mesa vira os primeiros casos do gold set.

O desenho só está validado quando estas perguntas têm resposta escrita, sem ambiguidade:

- [ ] O que o agente precisa fazer, e o que ele não faz?
- [ ] Como ele conversa (abertura, desenvolvimento, encerramento, voz)?
- [ ] Como ele interpreta as mensagens, e que contexto carrega?
- [ ] Que trechos, atos e menções o extrator devolve, e o que a ligação resolve em código?
- [ ] Que decisões são do código?
- [ ] Como o estado é controlado e registrado?
- [ ] Como o agente sabe onde está na conversa: agenda de assuntos, assunto ativo e expectativa aberta?
- [ ] O que o agente sabe responder, de que fonte, e o que faz quando não sabe?
- [ ] Que regras de negócio se aplicam, e onde cada uma mora?
- [ ] Como cada componente se liga ao outro?
- [ ] Como o funcionamento é validado?
- [ ] O que precisa estar pronto antes de cada etapa começar?

## Contrato por etapa

Cada etapa tem um contrato de construção, no mesmo espírito do `AGENTS.md`: o agente de código lê o contrato antes de começar a etapa e não começa etapa sem contrato preenchido. Um arquivo por etapa em `docs/stages/`.

```markdown
# Etapa: <nome>

Objetivo:
Entradas necessárias:
Responsabilidades:
Componentes a construir:
Dependências (o que precisa estar pronto antes):
Regras:
Não fazer nesta etapa:
Entregáveis:
Critérios de conclusão:
Como verificar antes de avançar:
```

Contratos-base do framework. O projeto copia e completa com o que é do cliente:

| Etapa | Objetivo | Depende de | Não fazer | Pronta quando |
| --- | --- | --- | --- | --- |
| Entrada e Carregar Contexto | Entregar a mensagem completa, a última fala enviada, a expectativa aberta, a agenda de assuntos e a lista fechada de alvos | Pacote do cliente e estado por assunto definidos | Chamar LLM; decidir qualquer coisa | Teste do montador de envelope (F3) e casos SEC de duplicata e concorrência passam |
| Interpretar: traduzir | Transformar a fala em trechos literais com ato e menções, sem ver o estado | Última fala, expectativa, glossário, schema da tradução | Dizer assunto, escopo ou próximo passo; ver a agenda | Acerto de trecho e de ato no gold set; cobertura (F4) no alvo |
| Interpretar: ligar | Ligar cada trecho à expectativa, a um assunto aberto, a um tipo ou a nenhum, por âncora; o modelo só aponta o que sobrou | Trechos conferidos, estado, pacote do cliente, dicionário de formas | Mover estado por marca não conferida | Toda ligação tem âncora ou marca (F4b); taxa de marcas não conferidas medida |
| Investigar | Abrir e atualizar a árvore por assunto; trazer o fato da fonte autorizada, filtrado pelo atributo pedido | Pacote do cliente (tipos, atributos, fontes), acessos | Responder ao cliente; inventar fato sem fonte; responder por aproximação quando há lacuna de cobertura | Suíte de recuperação no alvo; situação da ponta certa; lacuna de cobertura detectada |
| Decisão | Aplicar o efeito da expectativa e as guardas; escolher o movimento do assunto ativo | Guardas G0 a G8, catálogo de perguntas, saída do Investigar | Depender de texto livre do modelo; fechar, transferir ou executar sem guarda satisfeita | Núcleo testado sem modelo: casos CONV e TUR passam; replay do registro dá o mesmo estado |
| Resolver | Executar a ação e redigir a resposta do assunto ativo | Orientação, ferramentas, guia de voz | Decidir se a ação é permitida; afirmar ação não confirmada; citar fato de outro assunto | Testes de ação e verificador do redator (F8) passam |
| Esclarecer | Fazer a pergunta mínima, do catálogo, e gravá-la como expectativa antes de enviar | Pontas abertas, catálogo de perguntas, política de perguntas | Perguntar o que já foi dito; duas perguntas na mesma mensagem; pergunta de duplo sentido | Casos de lacuna passam; toda expectativa aponta para a fala enviada |
| Transferir e fechar | Entregar ao humano com a agenda inteira no pacote, só depois dos assuntos da IA e com aceite, ou encerrar | Guardas de transferência, calendário operacional, integração DeskRio | Prometer prazo que o calendário não confirma; transferir no meio; transferir por marca não conferida | Casos de handoff e de entrega passam |
| Construção conversacional | Definir como o agente fala em cada movimento | Entendimento do cliente | Guardar regra de negócio na persona ou no guia de voz | Diálogos de amostra aprovados pelo cliente; rubrica de naturalidade no alvo |
| Controle e evals | Estado por assunto, registro do turno só de acréscimo, tabela de alertas e agente diário, tracing, portão | Todas as anteriores | Publicar sem a suíte de erros | Portão de promoção verde |

## Passo a passo literal da Etapa 0

> 📐 A Etapa 0 é a mesma para agente e para plataforma, e começa sempre pelo quadro. O projeto nasce como uma pasta no VS Code com o arquivo do quadro dentro. Depois vem o escopo, as skills, os questionamentos, as pastas e, por último, o desenho da arquitetura no quadro. Nunca se parte de um quadro em branco.

### Arquivo do quadro (template)

Os arquivos atuais dos dois quadros (canvas e fluxo, versão de 30/12/2026) estão em `docs/architecture/diagrams/`, com os links no topo deste documento. O texto abaixo descreve uma versão antiga e fica só como histórico:

O arquivo é `.excalidraw.json`, o mesmo nome usado no repositório, em `docs/architecture/diagrams/canvas-agente.excalidraw.json`. O conteúdo é o quadro salvo em 12/11/2026, com os campos que o Excalidraw recalcula sozinho retirados para caber no limite de anexo; colunas, peças, legenda, modelos, onde roda, segurança e gate estão todos lá. Para plataforma, o template está no Framework Universal de Construção de Plataformas.

Como abrir: no VS Code, com a extensão Excalidraw (`pomdtr.excalidraw-editor`), o arquivo `.excalidraw.json` abre direto como quadro editável e continua sendo JSON versionado no Git. Fora do VS Code, abre em [excalidraw.com](http://excalidraw.com) pelo menu Abrir.

### A sequência

| Passo | O que acontece | Quem | Sai daqui |
| --- | --- | --- | --- |
| 0.1 Pasta e quadro | Criar a pasta do projeto, abrir no VS Code, copiar o template do quadro para `docs/architecture/diagrams/` | Matheus | Pasta versionada no Git com o quadro dentro |
| 0.2 Escopo | Dizer o que é o projeto: agente, plataforma ou os dois (dois quadros). Preencher a faixa do cliente em rascunho | Matheus | Faixa do cliente; `PRODUCT.md` v0 com objetivo e o que está fora |
| 0.3 Skills | Instalar as skills do Matt e rodar `/setup-matt-pocock-skills`; acrescentar as próprias do projeto e apontar no `AGENTS.md` o material dos dois modelos de texto na página de Skills do Notion (ver "Material de referência dos modelos") | Matheus mais agente de código | Skills instaladas; bloco "Agent skills" no `AGENTS.md`; `docs/agents/` |
| 0.4 Questionamentos | Rodar `/grill-me` (ou `/grill-with-docs`) sobre o escopo, cobrindo as sete dimensões da descoberta (incluindo canal, horário e regras externas), até cada decisão fechar ou virar pendência | Agente pergunta, Matheus e cliente respondem | Respostas classificadas (observada, informada, hipótese, pendente) em `docs/discovery/`; vocabulário em `CONTEXT.md` |
| 0.5 Pastas | Criar a estrutura completa do repositório e o `docs/FRAMEWORK.md` exportado desta página; configurar os segredos: projeto no gerenciador de segredos, `.env` cifrado com dotenvx e `.env.keys` fora da pasta (seção "Segredos: cofre e .env cifrado"); montar as instruções em três camadas, antes de qualquer outro arquivo do projeto (ver "Organização das instruções — passo 0.5"): `AGENTS.md` com o bloco "Regras do framework — uma por etapa" e o mapa, `CLAUDE.md` com `@AGENTS.md` na primeira linha, `.claude/rules/` com `paths:`, `docs/plans/`, `docs/decisoes/`, `docs/historico.md` e `docs/pendencias.md`, até 200 linhas somando o que carrega sempre; stack Python obrigatória: `requirements.txt` com versões fixas e sempre instalado, `pytest`, `bandit`, `ruff`, `pip-audit`, `debugpy` com `.vscode/launch.json` para a máquina e os testes; `.claude/` mapeado (settings, hooks, commands, skills) | Agente de código, com Matheus nos segredos | Árvore de pastas da seção "Setup do repositório"; `AGENTS.md` com o bloco e o mapa, importado pelo `CLAUDE.md`, até 200 linhas somados; `.env` cifrado no Git e inventário de segredos sem valores; `requirements.txt` |
| 0.5b Travas | Instalar T1 a T5 (plano ativo, hooks do agente, hook de commit, testes de arquitetura, go-live por estado e por auditoria) e demonstrar cada bloqueio (ver "Travas") | Agente instala; Matheus aprova a prova | `docs/plano-ativo.json`, `.claude/settings.json`, `.claude/hooks/`, `tests/test_arquitetura.py`, `scripts/conferir_instrucoes.py`, relatório da prova de bloqueio |
| 0.6 Dados | Preencher o mapa de dados; ler de 50 a 100 conversas reais, marcando por turno movimento, momento do cliente e nota na rubrica (ver "Hospitalidade conversacional"); começar o pacote do cliente: tipos de assunto com termos, destino, ação, atributos e fonte, e as formas de resposta curta vistas por tipo de pergunta | Matheus mais agente | `docs/sources/`; lista de tipos de assunto e atos; sinais de momento do público; primeiros casos do gold set; pacote do cliente v0 |
| 0.6b Modelo de dados | Desenhar com o cliente como os dados ficam guardados para a IA alcançar: os donos, o que fica debaixo de cada um, o contexto que muda a resposta e os itens em destaque de cada assunto; escrever as migrações e a leitura da IA; rodar o teste de alcance e o de restrições (ver "Modelo de dados — a árvore do cliente no banco") | Matheus mais agente, com o cliente | `docs/data/modelo.md` aprovado pelo cliente; `db/migrations/`; alcance e restrições verdes |
| 0.7 Desenho da arquitetura | O agente preenche o quadro com o prompt abaixo; Matheus abre, move as caixas e corrige | Agente desenha, Matheus aprova | Quadro com uma peça por coluna, modelo por papel, onde roda, segurança por coluna e setas com ponto de autorização; `docs/architecture/canvas.md` |
| 0.7b Desenho do fluxo e estrutura do projeto | Com a arquitetura fechada, desenhar o fluxo que vai ser construído (nós do n8n ou módulos do serviço), bloco por bloco, cada bloco com o seu post-it; desenhar a máquina de estados: situações e guardas por assunto, lista fechada da ligação, âncoras e dicionário de formas, catálogo de perguntas e pacote do cliente (ver a subseção Desenho da máquina de estados); definir a árvore de pastas do projeto | Agente desenha, Matheus aprova | `docs/architecture/diagrams/fluxo-agente.excalidraw.json`; um README por bloco em `docs/blocks/`; estrutura do projeto registrada |
| 0.8 Gold set v0 e casos | Gold set v0 rotulado por etapa (leitura, decisão, fala de referência) e separado em desenvolvimento, regressão e holdout; sem conversas no padrão, o gold set elevado (conversas reescritas pelo piso de hospitalidade, marcadas como simuladas, aprovadas pelo cliente); os vinte casos SEC (SEC-001 a SEC-020) e os dez casos TUR (TUR-001 a TUR-010) escritos sobre as tabelas e as faixas do passo 0.7b; os slices do gerenciamento da conversa (dois a quatro pedidos na mesma mensagem, resposta curta por tipo de expectativa, dúvida no meio do assunto ativo, pedido sem atributo, resposta parcial, contexto que muda a resposta, pergunta repetida, lacuna de cobertura, marca não conferida); bases e perguntas-ouro da busca | Matheus rotula, agente escreve | `docs/evals/gold/`, `tests/error_suite/`, `tests/casos/` |
| 0.9 Medir as peças | Primeira rodada de cada peça com modelo (extrator na tradução, modelo da ligação nos apontamentos, redator, embedding, reranker, transcrição, visão) sobre o gold set v0 e as bases de teste, com o critério escrito antes; o núcleo sem modelo passa nos casos antes; o resultado de cada peça fica registrado (ver "Medir antes de escolher"); calibração das faixas por campo, taxa de marcas não conferidas e medição de estabilidade em cinco passagens (ver "Decisão por sinais") | Agente roda; Matheus decide olhando a tabela | `docs/evals/rodadas/`, `scripts/rodar_casos.py`, `scripts/medir_rag.py`, `scripts/calibrar_faixas.py`, `config/faixas.yaml` |
| 0.10 Registro e plano | Um ADR por escolha material, cada um com a rodada que o sustenta; políticas; plano por fases, escrito só agora, com as peças já medidas e o escopo fechado | Agente | `docs/architecture/decisions/`, `docs/policies/`, `docs/plans/` |
| 0.11 Gate | Revisão do dono e do revisor de segurança | Matheus, em duas sessões | `docs/plans/gate-0.md` assinado |

### Desenho do fluxo — passo 0.7b

A arquitetura diz quais peças o agente tem. O fluxo diz como elas viram nós e módulos. Os dois são desenhados na Etapa 0, porque só dá para escrever lógica quando se sabe onde cada bloco começa e termina; sem isso, cada etapa é construída isolada e o resultado precisa de remendo para se falar.

O fluxo só é desenhado depois de três coisas estarem fechadas: quem é o cliente e o que ele precisa; quanto material existe (conversas, documentos, acessos) e quais são as pendências; o nível de complexidade e o porte do agente. Com isso, a arquitetura é definida (entrada, extrator, recuperação, modelos, onde roda) e o fluxo é rabiscado em cima dela.

**Estrutura padrão da entrada nos fluxos em n8n — implementação de referência.** O fluxo "Fluxo padrão" (id `tLCiO0yxbU3NCkss`, 31 nós, lido em 30/11/2026) é a implementação de referência do bloco de Entrada: peças M2 (áudio), M3 (imagem), B3 (buffer deslizante) e a trava por conversa. Todo agente novo em n8n parte dele. O único nó com conteúdo de cliente é o de leitura de imagem (prompt de um cliente); o conceito é o mesmo para todos.

```txt
Webhook (DeskRio, GET, responde na hora)
  → É texto?  (mediaType == "chat")
       sim → Texto1 (pergunta, name, Ticketid) → Filtra webhook
       não → Audio Permite (mediaType == "audio")
              sim → Tem Url? → Tem áudio? → Baixando Media → .oga→.ogg → Áudio em base64
                     → Transcrever áudio (OpenRouter, gpt-4o-transcribe, pt) → Filtra webhook
                     sem URL → Fallback audio (pede para reenviar) → fim
              não → Permite Image? (mediaType == "image")
                     → resolve URL da imagem → Tem imagem? → Baixar Imagem → Imagem em base64
                     → Transcrever Imagem/Video (OpenRouter, visão, JSON estrito) → Filtra webhook
                     sem URL → Fallback imagem (pede para reenviar) → fim
  → Filtra webhook (normaliza: message, Audiomessage, imagem, legenda, Nome, telefone, Ticketid, saudação)
  → Criando Buffer ticket (Redis RPUSH em ticketId:<id>)
  → Wait 15 s
  → Puxar Mensagem Buffer Ticket (Redis GET da lista)
  → Última mensagem é a última recebida?
       não → NoOp (outra execução mais nova vai consolidar)
       sim → Check lock (Redis GET lock:ticket:<id>) → Lock existe?
              sim → NoOp (turno já em processamento)
              não → Set Lock (TTL 30 s) → Apaga Buffer Ticket
                     → Consolidar Mensagens (dedup, junta com \n, anexa [IMAGEM: tipo] + legenda)
                     → Mensagem (texto único do turno; daí em diante, Carregar Contexto)
```

Nó a nó, com o que cada um garante:

| Nó | Tipo | O que faz | Peça do framework |
| --- | --- | --- | --- |
| Webhook | Webhook | Recebe o evento do DeskRio e responde imediatamente | Entrada, passo 1 (receber) |
| É texto? / Audio Permite / Permite Image? | IF em cascata sobre `mediaType` | Roteia por tipo: chat, audio, image. Qualquer outro tipo (figurinha, documento, localização) hoje cai fora sem resposta | Passo 3 (normalizar por tipo) |
| Texto1 | Set | Extrai pergunta, nome e ticket do corpo | Normalização de texto |
| Tem Url? | Code | Resolve a URL do áudio em quatro fontes, na ordem: lastMediaMessage, lastMessage, mediaUrl, messageJson | M2 |
| Tem áudio? | IF | Sem URL válida vai para o fallback | M2 |
| Baixando Media → Code (.oga→.ogg) → Áudio em base64 | HTTP + Code | Baixa o binário, corrige a extensão, detecta o formato real pelos bytes (ogg, wav, flac, m4a, webm, mp3) e converte em base64 | M2 |
| Transcrever áudio - OpenRouter | HTTP | POST em `/audio/transcriptions`, modelo gpt-4o-transcribe, idioma pt; devolve `text`. Substituiu a Azure em 08/10 | M2; único LLM do áudio |
| Fallback audio / Fallback imagem | HTTP (DeskRio ia-messages/send) | Responde ao cliente pedindo para reenviar quando a mídia não pôde ser carregada | Regra "resposta para tipo não suportado" |
| Code in JavaScript1 (resolve imagem) → Tem imagem? → Baixar Imagem → Imagem em base64 | Code + IF + HTTP + Code | Mesmo esquema do áudio; se o download falhar, usa a URL original ou o thumbnail em base64 | M3 |
| Transcrever Imagem/Video | HTTP (OpenRouter, modelo de visão, JSON strict) | Classifica a imagem (comprovante, documento, carteirinha, print, outro) e descreve o conteúdo útil, sem dado pessoal. **Prompt por cliente** | M3; único LLM da imagem |
| Filtra webhook | Set | Normaliza tudo em um objeto só: `message`, `Audiomessage`, `imagem` ("\[IMAGEM: tipo\] descrição"), `legenda`, `Nome`, `telefone`, `Ticketid`, `saudacao` por horário | Contrato de saída da mídia |
| Criando Buffer ticket | Redis push | Empilha a mensagem na lista do ticket | B3 |
| Wait | Wait 15 s | Janela do buffer | B3 (janela) |
| Puxar Mensagem Buffer Ticket | Redis get | Lê a lista inteira | B3 |
| Última mensagem é a última recebida? | IF | Só a execução da última mensagem segue; as outras morrem. É o que faz a janela ser deslizante | B3 (deslizante) |
| Check lock / Lock existe? / Set Lock | Redis get + IF + set com TTL 30 s | Trava por conversa: uma execução por ticket por vez | Passo 5 (trava) |
| Apaga Buffer Ticket | Redis delete | Limpa a lista depois de assumir o turno | B3 |
| Consolidar Mensagens | Code (v5) | Junta as mensagens, remove duplicatas consecutivas, anexa a imagem só se for real ("\[IMAGEM:") e a legenda só se tiver conteúdo; devolve um item | Passo 4 (buffer) |
| Mensagem | Set | O texto único do turno. Fim do bloco de Entrada | Saída do bloco |

O que é igual em todo cliente: todos os nós e a ordem. O que muda por cliente: o prompt de leitura de imagem e vídeo (categorias e o que descrever dependem do negócio), o prompt ou modelo de transcrição de áudio se o público pedir, os 15 s da janela e os 30 s da trava, a credencial do DeskRio e o fuso da saudação. São os parâmetros do bloco de Entrada e ficam no README dele.

O que o framework pede e o fluxo padrão ainda não tem, para entrar na próxima versão do padrão: deduplicação pelo id da mensagem do provedor (passo 2); resposta para tipo não suportado (figurinha, documento, localização, contato), que hoje cai no vazio; teto máximo de espera do buffer, além da janela de 15 s; marca de origem do texto (digitado, transcrito, lido de imagem) carregada até o extrator; liberação explícita da trava no fim do turno, em vez de depender só do TTL; e o Carregar Contexto como nó próprio depois de "Mensagem".

**Blocos do fluxo.** Depois da entrada, o fluxo é dividido em um bloco por etapa, na ordem do turno:

| Bloco | Contém | Entra | Sai |
| --- | --- | --- | --- |
| Entrada | Webhook, erro, tipo de mídia, filtro, buffer, nó de mensagem, Carregar Contexto | Evento do DeskRio | Envelope de contexto |
| Interpretar | Chamada do extrator, verificação da tradução (F4), ligação (F4b) | Envelope | Trechos conferidos e ligados |
| Decisão | Função de decisão (um nó de código só) | Trechos ligados + estado | Conduta e próximo bloco |
| Investigar | Consultas, RAG, APIs | Conduta que pede fato | Evidência com fonte |
| Resolver | Execução de ação, redator, verificador | Orientação da Decisão (conteúdo, não frase) + evidência + persona | Texto aprovado |
| Esclarecer | Pergunta mínima, do catálogo, gravação da expectativa | Conduta de lacuna | Expectativa registrada antes do envio |
| Transferir e fechar | Pacote de handoff, integração DeskRio, encerramento | Gatilho TR ou fim | Conversa entregue ou fechada |
| Saída | Envio em bolhas, outbox, gravação da fala enviada com a expectativa, registro do turno | Texto aprovado | Mensagem no canal; evento gravado |

**Post-it obrigatório por bloco.** No quadro, cada bloco tem uma nota colada. Embaixo da nota, no repositório, fica o README do bloco, em `docs/blocks/<bloco>.md`. Nenhum bloco é construído sem o README preenchido, e o agente de código lê o README antes de tocar no bloco.

```markdown
# Bloco: <nome>

Papel: <o que este bloco faz, em uma frase>
Entra: <o que recebe, com o nome do contrato>
Sai: <o que entrega, com o nome do contrato>
Nós ou módulos: <lista, na ordem>
Usa LLM: <não | sim: qual modelo, qual prompt, onde o prompt está versionado>
Parâmetros por cliente: <o que muda de cliente para cliente, ex.: prompt de transcrição>
Depende de: <blocos ou dados que precisam existir antes>
Regras: <o que este bloco nunca faz>
Erros previstos: <o que pode falhar e a conduta>
Testes: <suíte que cobre o bloco>
Status: <desenhado | em construção | pronto>
```

O post-it no quadro traz só as três primeiras linhas (papel, entra, sai) e o link para o README.

Template pronto: [fluxo-agente.excalidraw.json](../architecture/diagrams/fluxo-agente.excalidraw.json), com os nove blocos (Entrada pelo Fluxo padrão, Interpretar, Decisão, Investigar, Resolver, Esclarecer, Transferir e fechar, Saída e Falha), os nós que faltam no Fluxo padrão tracejados, e um README por bloco em [docs/blocks](../blocks/README.md).

![Fluxo do agente](../architecture/diagrams/fluxo-agente.png)

**Estrutura do projeto.** Definida no mesmo passo, antes do código. Para serviço próprio, a árvore é a de "Setup do repositório", com `src/` espelhando os blocos. Para n8n, o repositório guarda o JSON exportado de cada fluxo em `flows/`, os prompts em `prompts/` e os nós de código em `src/`, para que a suíte de erros rode fora do n8n.

Por que nessa ordem: o escopo vem antes das skills porque decide qual quadro e quais skills de modelo entram; as skills vêm antes dos questionamentos porque o `/grill-me` é uma delas; os questionamentos vêm antes das pastas porque é deles que sai o vocabulário e o que cada pasta vai conter; o desenho vem por último porque só dá para escolher peça quando se sabe onde mora cada dado.

Alinhamento com o setup do Matt: o `/setup-matt-pocock-skills` pergunta o issue tracker, os rótulos de triagem e o layout dos documentos de domínio. Responda com arquivos locais (ou o tracker do projeto) e com `CONTEXT.md` como documento de vocabulário. O `CONTEXT.md` é o arquivo de linguagem de domínio do setup do Matt e passa a ser o único glossário do projeto; onde algum trecho antigo citar o glossário, o arquivo é o `CONTEXT.md`.

### Desenho da máquina de estados — passo 0.7b

O fluxo diz por onde a mensagem passa; a máquina de estados diz onde a conversa está. Ela é o coração do fluxo: sem ela, quem decide a posição é o extrator, e um erro de leitura leva a conversa para o lugar errado. É desenhada no mesmo passo do fluxo, depois da descoberta e antes de qualquer prompt, em cinco passos e nesta ordem. O funcionamento está em Máquina de estados da conversa; aqui fica como desenhar.

1. **Pacote do cliente: tipos de assunto.** A partir do processo de atendimento (descoberta C), do mapa de dados (descoberta D) e das conversas reais lidas no passo 0.6, liste cada coisa que o cliente pede como um tipo de assunto: os termos pelos quais ele aparece nas conversas, o destino (`ia` ou `equipe`), a ação (`responder`, `transferir`, `coletar` com os campos, `executar` com os campos), os atributos que a fonte sabe responder e a fonte com autoridade, que é o endereço do assunto no modelo de dados. Vai para `docs/conversation/respostas.yaml`, aprovado pelo cliente. O que não está nele é lacuna de cobertura: o agente não responde por aproximação.
2. **Situações e guardas.** As situações do assunto, da ponta e da expectativa são as do framework (ver Máquina de estados da conversa); o que o projeto desenha é a guarda de cada transição que depende do cliente: o que fecha um assunto, quando a transferência pode ser anunciada, que ações exigem confirmação, o limite de esclarecimentos. Vai para `docs/architecture/dados-estados.md`, no formato da tabela de guardas.
3. **Lista fechada da ligação e schema da tradução.** O schema do extrator é um só, em toda posição: os atos e os tipos de menção. A lista fechada que a ligação pode apontar é montada pelo código a cada turno (expectativa aberta, assuntos abertos, tipos de assunto); o que o projeto define é o rótulo de cada tipo e as chaves (unidade, filial, produto) que separam dois assuntos do mesmo tipo. Vai para `docs/architecture/extrator.md`.
4. **Âncoras e dicionário de formas.** Para cada tipo de pergunta do catálogo: as formas de resposta curta já vistas nas conversas reais, por resposta ("só isso", "blz" e "obrigado" para `nada_mais`; "faltou" para `faltou_algo`); botão ou lista do WhatsApp quando o canal permite; e o parser de cada campo (CPF, data, hora, telefone, valor) com a sua validação. Forma nova entra pela fila de revisão. Vai para `docs/architecture/extrator.md`, seção âncoras.
5. **Catálogo de perguntas.** Toda pergunta que o agente pode enviar, com o tipo, as respostas que admite e o efeito de cada uma (`check_de_fechamento`, `escolha`, `coleta` por campo, `confirmacao_acao`, `confirmacao_transferencia` e as do cliente). Pergunta em que respostas opostas levam à mesma saída não entra. Vai para `docs/conversation/respostas.yaml`, junto do pacote.

```yaml
# docs/conversation/respostas.yaml — o pacote do cliente
tipos_de_assunto:
  preco_limpeza:
    termos: ["limpeza", "profilaxia"]
    destino: ia
    acao: responder
    atributos: [preco, duracao]
    fonte: tabela de preços
  agendar:
    termos: ["agendar", "marcar"]
    destino: ia
    acao: executar
    campos: [servico, data, periodo]     # cada campo tem parser
    fonte: agenda
  convenio:
    termos: ["convênio", "convenio", "plano"]
    destino: equipe
    acao: transferir
chaves:
  unidade: {centro: ["centro"], norte: ["zona norte", "norte"]}
perguntas:
  check_de_fechamento: {nada_mais: fechar_assunto, faltou_algo: perguntar_o_que_faltou}
  confirmacao_acao: {aceitou: executar, recusou: perguntar_o_que_mudar}
  confirmacao_transferencia: {aceitou: transferir, recusou: manter}
formas_conferidas:
  check_de_fechamento: {nada_mais: ["só isso", "ok", "obrigado"], faltou_algo: ["faltou"]}
  confirmacao_acao: {aceitou: ["sim", "pode", "confirma"], recusou: ["não"]}
```

Como se valida: no teste de mesa, cada turno registra a agenda antes, os trechos, a ligação de cada um (âncora ou marca), o efeito da expectativa, a guarda que disparou e a agenda depois. Um trecho que fica sem alvo quando devia ter, uma pergunta fora do catálogo ou um assunto sem tipo no pacote voltam o desenho para correção. Os casos TUR-001 a TUR-010 e os slices do gerenciamento da conversa são escritos sobre o pacote e sobre as faixas no passo 0.8. No quadro do fluxo, o post-it da máquina de estados aponta para os três arquivos.

### Organização das instruções — passo 0.5

Revisão de 08/12/2026. Em projetos reais, o `CLAUDE.md` passou de 2.000 linhas: plano, decisões, histórico, pendências e regras no mesmo arquivo. O agente de código lia tudo a cada sessão, a regra de hoje ficava enterrada na de ontem, e ele saiu do plano mais de uma vez. O defeito é da arquitetura das instruções, não do modelo. A correção é a mesma do Framework Chatbot (seção 15.1): cada informação no seu lugar, e só o que vale em toda sessão carregando sempre.

O que a documentação de memória do Claude Code diz ([Anthropic, memória do Claude Code](https://code.claude.com/docs/en/memory), conferida em 08/12/2026):

- O `CLAUDE.md` é carregado no início de toda sessão e é contexto, não configuração imposta. Para impedir uma ação, hook e `permissions.deny` (ver "Travas").
- Mirar menos de 200 linhas por arquivo: arquivo longo consome mais contexto e reduz a obediência. Instruções contraditórias fazem o agente escolher uma ao acaso.
- `@caminho` importa: o arquivo importado é expandido e carregado na sessão junto do `CLAUDE.md`, até quatro saltos. Importar organiza, mas não reduz o custo: um `CLAUDE.md` de 2.000 linhas quebrado em arquivos importados continua carregando as 2.000.
- `.claude/rules/*.md` com `paths:` no cabeçalho carrega só quando o agente lê ou edita um arquivo que casa com o padrão; sem `paths:`, carrega sempre.
- O Claude Code lê o `AGENTS.md` sozinho só quando não existe `CLAUDE.md` (versão 2.1.277 em diante), e não em todas as sessões: em versão anterior, com o plugin que lê o `AGENTS.md` desligado ou na primeira sessão depois de atualizar, ele lê só o `CLAUDE.md` (revisão de 09/12/2026). Para ter uma fonte só, que vale em todas as sessões e para todos os agentes de código, o `CLAUDE.md` começa com `@AGENTS.md`; abaixo do import, só o que é do Claude Code. Um `CLAUDE.md` que diz em palavras "leia o AGENTS.md" não basta: o agente só vê o arquivo se decidir abri-lo.
- `@` dentro de crase ou de bloco de código não importa nada. Por isso o mapa cita caminhos entre crases e não pesa na sessão.

Regra do framework: três camadas, cada informação no seu lugar.

| Camada | Arquivo | Carrega | O que vai |
| --- | --- | --- | --- |
| 1. Toda sessão | `AGENTS.md` (fonte única, para qualquer agente de código) | Sempre (importado pelo `CLAUDE.md`) | Como trabalhar; o bloco "Regras do framework — uma por etapa"; stack e comandos; segredos; commits; no fim, o mapa "Onde está cada coisa" |
| | `CLAUDE.md` | Sempre | Primeira linha `@AGENTS.md`; abaixo, só o que é do Claude Code: hooks, regras por caminho, comandos e skills do `.claude/` |
| 2. Uma parte do código | `.claude/rules/<tema>.md` com `paths:` | Quando o agente lê ou edita os arquivos que casam | O como de cada regra onde ela vale: prompts (`prompts/**`), máquina, decisão e fronteiras (`src/**`, `config/**`, `docs/conversation/**`), testes e suíte de erros (`tests/**`) |
| 3. Registro | `docs/plano-ativo.json` | Início da sessão e a cada edição (T1 e T2) | Passo ativo, arquivos permitidos, critério, estado, plano citado e `sempre_editaveis` |
| | `docs/plans/AAAA-MM-DD-<nome>.md` | Quando o agente abre | O texto inteiro de cada plano aprovado, com as mudanças datadas; `gate-0.md` e `handoff.md` também moram aqui |
| | `docs/decisoes/AAAA-MM-DD-<assunto>.md` | Quando o agente abre, antes de perguntar | Uma decisão do Matheus ou do cliente por arquivo: data, quem, o quê, por quê, o que muda; a substituída aponta a nova |
| | `docs/architecture/decisions/` | Quando o agente abre | ADR: por que uma peça foi escolhida, com a rodada que sustenta a escolha |
| | `docs/historico.md`, `docs/pendencias.md` | Quando o agente abre | Passos concluídos com prova (commit, teste); o que está em aberto, com responsável |

- Até 200 linhas somando o que carrega sempre: `CLAUDE.md`, o `AGENTS.md` importado e as regras sem `paths:`.
- Decisão nunca entra no `AGENTS.md` nem no `CLAUDE.md`. A do Matheus ou do cliente vai para `docs/decisoes/`; a escolha de peça vai para ADR; as duas antes de qualquer execução que dependa delas. `AGENTS.md` e `CLAUDE.md` só mudam quando uma regra muda.
- Decisão e ADR não se confundem: a decisão diz o que o responsável escolheu (escopo, regra do cliente, mudança de plano, forma de trabalhar); o ADR diz por que uma peça foi escolhida e traz a rodada de medição.
- O mapa é referência, não import: caminhos entre crases, sem `@`. O agente abre quando o assunto aparece.
- O framework vem junto com o projeto: `python scripts/trazer_framework.py` copia as partes para `docs/framework/`, com a versão de origem em `VERSAO`. É consulta, aberta quando o assunto aparece; não é importado nem carregado em toda sessão, porque contexto é recurso finito ([Anthropic, Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)).
- Regra nova no `AGENTS.md` vem com o hook ou o teste que a prova (ver "Travas").
- Proteções: `AGENTS.md`, `CLAUDE.md`, `.claude/` (regras e hooks), o plano aprovado citado e o `plano-ativo.json` só o Matheus muda (T2). Decisões, histórico, pendências e `handoff.md` ficam em `sempre_editaveis` no plano ativo: o agente registra neles sem pedir passo novo, mas só enquanto o passo ativo tem o `autorizo` do Matheus; sem o `autorizo`, nem os registros passam (decisão de 28/12/2026: tudo depende da permissão dele).
- A T4 confere (`scripts/conferir_instrucoes.py`, no `pytest` e no hook de commit): o `AGENTS.md` existe e é importado na primeira linha do `CLAUDE.md`; cada import existe; o que carrega sempre não passa de 200 linhas; toda regra em `.claude/rules/` tem `paths:`; cada caminho do mapa existe; o plano citado no `plano-ativo.json` existe. Referência quebrada deixa a suíte vermelha.
- Na primeira sessão depois de montar, `/context` (ou `/memory`) mostra o `CLAUDE.md` e o `AGENTS.md` entre os arquivos de memória, e o hook de início de sessão mostra o passo ativo.

Os modelos estão em `referencia/` deste repositório: `AGENTS.md`, `CLAUDE.md`, `.claude/` (settings, hooks e `rules/`), `docs/plano-ativo.json`, `docs/plans/`, `docs/decisoes/`, `docs/historico.md`, `docs/pendencias.md` e `scripts/conferir_instrucoes.py`. O projeto copia, troca o nome e o cliente e completa o mapa. O próprio repositório do framework segue a mesma organização.

### Quando o plano muda

Projeto real muda no meio. Sem regra para isso, o agente de código fica entre o plano antigo e o novo.

**Plano que muda não é editado: é substituído.**

1. A decisão que motivou a mudança é registrada em `docs/decisoes/`, com data e motivo.
2. O plano novo vai para um arquivo novo em `docs/plans/`. Nas primeiras linhas, diz qual substitui (`Substitui:` e o nome do antigo).
3. O plano antigo fica onde está, com a marca `Substituído por` e o nome do novo. Ele não é apagado: é o histórico.
4. O `docs/plano-ativo.json` passa a apontar para o plano novo. Só o Matheus muda esse arquivo.
5. As orientações que dependiam do plano antigo são substituídas do mesmo jeito.
6. No início de cada sessão, o hook mostra ao agente de código o plano que vale e o que foi substituído.

A T4 recusa o plano marcado como substituído como plano que vale (`scripts/conferir_instrucoes.py`). O que já estava em andamento e continua valendo não é reaberto: segue, enquadrado na estrutura nova.

A regra vem do registro de decisão de arquitetura, em que a decisão superada é mantida e marcada, não reescrita ([Nygard, Documenting Architecture Decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions); [Fowler, Architecture Decision Record](https://www.martinfowler.com/bliki/ArchitectureDecisionRecord.html); [GitHub, Spec Kit: Spec Persistence Models](https://github.github.com/spec-kit/concepts/spec-persistence.html)).

### AGENTS.md — uma regra por etapa do framework

O framework só vale se o agente de código o seguir a cada sessão, e o agente carrega o `CLAUDE.md`, e com ele o `AGENTS.md` importado, antes de tudo. Por isso cada etapa do framework vira uma regra curta no `AGENTS.md` do projeto, com o arquivo que a prova; o como de cada regra, para a parte do código em que ela vale, fica em `.claude/rules/`. O bloco entra no passo 0.5 e é conferido no gate; regra nova no framework é regra nova aqui, no mesmo commit, e no modelo `referencia/AGENTS.md`.

```markdown
## Regras do framework — uma por etapa

0. Etapa 0 antes de código: nenhum prompt, fluxo ou módulo começa antes do gate
   (`docs/plans/gate-0.md` assinado). Toda mudança termina com a releitura de
   `docs/FRAMEWORK.md` inteiro; o que ficou incoerente é corrigido no mesmo commit.
1. Entrada só pelo Fluxo padrão: mídia, buffer, trava e Carregar Contexto antes de
   qualquer modelo. Toda mensagem tem resposta (`docs/blocks/entrada.md`).
2. O extrator só traduz língua para código: não julga, não decide, não planeja. Sem ver
   o estado, devolve trechos literais da mensagem atual com ato e menções; nenhum campo de
   assunto, posição, resposta ou transferência; ligar é do código (`docs/architecture/extrator.md`).
3. O estado é do código, por assunto: situação, pontas e expectativa só mudam por efeito
   de ligação conferida ou por guarda satisfeita; marca não conferida nunca fecha,
   transfere nem executa (`docs/architecture/dados-estados.md`).
4. Escopo, atributos e fontes vêm do pacote do cliente, por tipo de assunto; sem linha ou
   sem dado, lacuna de cobertura: alerta e equipe (`docs/conversation/respostas.yaml`).
   O Investigar cruza o que a base tem do assunto com o pedido: sem atributo, os itens em
   destaque; faltando o atributo, diz o que tem e transfere; resposta que muda com o
   contexto ou com o dono do fato, pergunta com as opções da base; nada é dito fora da base
   (`docs/data/modelo.md`).
5. O redator recebe orientação, nunca frase: aconteceu, precisa, opções, resposta
   base; os exemplos do prompt ensinam o caminho, não a frase. Verificador em código
   antes de enviar (`prompts/redator.md`, `docs/blocks/resolver.md`).
6. Medir antes de escolher: nenhuma peça com modelo (modelo, prompt, embedding,
   reranker) entra sem rodada registrada em `docs/evals/rodadas/` e ADR. Critério
   escrito antes; `rodar_casos.py` para conversa, `medir_rag.py` para busca. Modelos
   de texto: Claude Haiku 5.5 e Gemini 3.5 Flash-Lite; antes de prompt, chamada ou
   parâmetro, consultar o material do modelo na página de Skills do Notion.
7. Gold set: desenvolvimento, regressão e holdout separados por conversa; o que foi
   exemplo de prompt não mede; juiz LLM só calibrado contra rótulo humano
   (`docs/evals/gold/`).
8. Todo erro vira caso em `tests/error_suite/` antes da correção; nada é publicado
   com a suíte vermelha.
9. Core e persona separados: regra no core, voz em `persona.yaml` e `voz.yaml`. Toda fala
   segue o piso de hospitalidade e a leitura do momento (skill `hospitalidade-conversacional`).
10. Canal: janela de 24 h, horário humano, expiração e retomada vêm de
    `docs/conversation/canal.yaml`; o código calcula, o modelo recebe o fato.
11. Segredos: dotenvx com chaves no cofre; nunca ler `.env.keys` nem imprimir segredo.
12. Commits: autor e co-autor (Co-Authored-By) Matheus Pereira Ribeiro; nenhum outro
    nome e sem link de sessão; mensagem em português dizendo o que e por quê.
13. Toda saída de modelo é verificada em código na fronteira antes de seguir (F1 a F10 em
    "Fronteiras de verificação"): o que entra no extrator, o que sai dele (mensagem, catálogo,
    posição), o que chega à máquina, o que o Investigar devolve e o que o redator escreve.
    Modelo verificando modelo é medida em amostra, nunca portão. Toda fronteira tem caso
    na suíte de erros.
14. Decisão por sinais: campo que muda o caminho do atendimento decide por sinal
    independente do extrator, em três faixas calibradas em `config/faixas.yaml`; na
    ambígua, o caminho seguro. Mesma leitura e mesmos sinais, mesma decisão. Falha no
    extrator é hipótese de arquitetura antes de ser de prompt.
15. Travas: trabalhar só no passo ativo de `docs/plano-ativo.json`; hooks em
    `.claude/settings.json` bloqueiam o resto; commit só com pytest, bandit e ruff verdes;
    go-live só no estado `autorizado` e com a auditoria do commit aprovada
    (`python scripts/auditar.py`).
16. Stack Python: `requirements.txt` fixo e sempre instalado, `pytest`, `bandit`, `ruff`,
    `pip-audit`, `debugpy`; antes de fixar versão, conferir se é a mais recente. Linux; no
    Windows, WSL. Pastas só as da árvore do projeto (`scripts/conferir_arvore.py`).
17. Instruções em três camadas: este arquivo (regras de toda sessão e o mapa), importado
    pelo CLAUDE.md, até 200 linhas somando o que carrega sempre; regra de uma parte do
    código em `.claude/rules/` com `paths:`; plano, decisão, histórico e pendências em
    `docs/`. A T4 confere (`scripts/conferir_instrucoes.py`). Plano que muda é substituído
    em arquivo novo, nunca editado; o framework fica em `docs/framework/`, para consulta.
18. Perguntar com contexto, corrigir na causa, sem remendo: nada fora do passo ativo sem
    proposta (o quê, por quê, verificado, testado, impacto) e sem o `autorizo` do Matheus
    no passo; comando no terminal passa pela mesma trava que a edição; toda correção
    segue o rastro do turno (registro e trace no Langfuse) até a etapa onde o erro nasceu,
    o caso é escrito nela, a correção é feita nela e a suíte inteira roda depois; nenhum
    `if` para um caso, `except` que engole erro, valor fixo para passar teste ou ajuste de
    prompt para tapar erro de código. A T3 confere (`scripts/conferir_passo.py`, `ruff`).
19. Comando que mexe no que é do Matheus (instalar o que é protegido, enviar ao GitHub,
    deploy, banco, n8n, segredos) o agente não roda por conta própria: entrega o comando
    pronto, diz onde rodar (terminal do WSL, ou Git Bash quando for o caso) e o que deve
    aparecer; o Matheus roda e devolve a saída. Testes, conferências e auditoria, o agente
    roda. A T2 barra o protegido, o banco, o n8n e as chaves; a T5, o deploy.
```

### Travas — passo 0.5b

O `CLAUDE.md`, e o `AGENTS.md` que ele importa, é contexto, não trava. A Anthropic diz isso com todas as letras: o arquivo é carregado em toda requisição, deve ficar curto e denso, abaixo de cerca de 200 linhas, e cada linha custa contexto e adesão ([Anthropic, Claude Code](https://support.claude.com/en/articles/14553240-give-claude-context-claude-md-and-better-prompts.md)). O que impede o agente de código de sair do plano é o que roda fora do modelo: um hook que bloqueia a ação antes de ela acontecer, e um teste que falha. Nos hooks do Claude Code, `PreToolUse` com código de saída 2 bloqueia a chamada e devolve o motivo ao agente; código 1 não bloqueia nada ([documentação de hooks](https://docs.anthropic.com/en/docs/claude-code/hooks)). Trava que falha em silêncio não é trava: toda trava tem prova de bloqueio e falha com código de saída e registro.

Cinco travas, instaladas no passo 0.5b, antes de qualquer alteração funcional:

| Trava | O que é | O que protege | Prova de bloqueio |
| --- | --- | --- | --- |
| T1 Plano ativo | `docs/plano-ativo.json`: passo atual, tipo (`construcao`, `correcao`, `medicao`), arquivos permitidos, critério de aceite, estado (`planejado`, `implementado`, `validado`, `autorizado`), `proposta` (o quê, por quê, verificado, testado, impacto), `autorizacao` (a palavra `autorizo`, escrita pelo Matheus, com quem e quando) e, em correção, `causa` (etapa onde o erro nasceu, fronteira, rastro no Langfuse ou no registro do turno) | O escopo e a permissão. Passo novo, arquivo fora da lista ou mudança do plano só com o `autorizo` do Matheus, registrado no próprio arquivo; tudo que não está escrito no passo é proposta com contexto antes de ser ação; sem o `autorizo` no passo ativo, nenhuma edição e nenhum comando que escreve passam, nem no arquivo permitido | Teste que lê o plano e reprova se houver passo sem critério, sem arquivos, sem proposta ou sem `autorizo`; prova de bloqueio com um plano sem `autorizo` |
| T2 Hooks do agente | `.claude/settings.json` com `PreToolUse` em toda ferramenta que edita, roda comando ou age fora (`Edit`, `Write`, `NotebookEdit`, `Bash`, `PowerShell`, `Monitor` e as de MCP) e, para as chaves, também nas de leitura e busca: bloqueia edição fora dos arquivos do passo ativo; bloqueia edição de `AGENTS.md`, `CLAUDE.md`, `docs/plano-ativo.json`, do plano aprovado que ele cita, de `.claude/` (regras e hooks), de `.git/`, dos scripts da T3 e do que estiver em `protegidos_do_projeto`, deixando os `sempre_editaveis` (decisões, histórico, pendências, handoff) fora da lista do passo, mas não fora do `autorizo`: sem ele no passo ativo, nem os registros passam. O comando é lido como o shell lê, com aspas, heredoc, encadeamento e subcomando (`.claude/hooks/trava.py`), não por busca de texto: o sinal de maior na mensagem do commit é texto; fora de aspas, é escrita. O que escreve passa pela mesma lista da edição; arquivo protegido só pode aparecer em comando de leitura conhecido; destino que não dá para ler (variável, código embutido que escreve) é bloqueado. Ferramenta que age fora do repositório (MCP que muda, banco, n8n, envio por HTTP) só passa se estiver em `ferramentas_permitidas` do passo. Hook com defeito, sem Python ou com plano ilegível bloqueia tudo, porque no Claude Code só o código 2 barra e qualquer outro erro liberaria. `git commit -n`, `--no-verify`, `core.hooksPath`, `push --force` e `.env.keys` são recusados em qualquer forma; as chaves também quando o comando as alcança sem citar o nome, por curinga ou lendo o que a lista da pasta devolve; `SessionStart` mostra o passo ativo, a proposta inteira e se o `autorizo` está lá | O agente fora do passo, as regras que ele não pode mudar sozinho e o contorno pelo terminal | Script `.claude/hooks/prova.sh`, com 161 casos hoje: o que tem de bloquear e o que tem de passar, como o commit com co-autoria que a regra 12 exige |
| T3 Hook de commit | `.git/hooks/pre-commit`: `pytest`, `bandit -lll`, `ruff check`, `conferir_instrucoes.py`, `conferir_passo.py` e a prova de bloqueio antes de todo commit; `--no-verify` proibido pelo T2. O `conferir_passo.py` é a regra 18 em código: recusam o commit o passo ativo sem `proposta` ou sem `autorizo`; qualquer arquivo fora do passo, venha de edição, terminal ou script; passo `correcao` sem `causa` ou sem caso novo ou alterado em `tests/error_suite/cases/` (na prova de bloqueio, quando o erro é da trava); e código Python ou JS/TS com marcador de remendo (`TODO`, `FIXME`, `HACK`, `XXX`, `workaround`, `gambiarra`) ou erro engolido (`except: pass`, `catch {}`) | Commit com teste vermelho, falha de segurança, código sujo, ação sem permissão registrada, correção de sintoma ou remendo | Commit de teste com um teste quebrado, com proposta vazia, com correção sem caso e com `FIXME` em `src/` é recusado; `tests/test_arquitetura.py` prova cada um |
| T4 Testes de arquitetura | `tests/test_arquitetura.py`: o schema do extrator não tem campo de posição, resposta ou transferência; toda fronteira F1 a F10 tem caso; os limiares vêm de `config/faixas.yaml`. `tests/test_dados.py`: todo assunto da IA alcança dado em dia, todo dado tem caminho até a IA e o banco recusa dado inválido. `scripts/conferir_arvore.py`: nada fora da árvore do projeto. `scripts/conferir_instrucoes.py`: plano marcado como substituído não é aceito como plano que vale; o `CLAUDE.md` importa o `AGENTS.md` na primeira linha, o que carrega sempre soma até 200 linhas, toda regra de `.claude/rules/` tem `paths:`, cada caminho do mapa e o plano citado existem | Divergência entre o desenho e o código, e instruções que voltam a crescer | Rodam no `pytest` e no T3 |
| T5 Go-live | Publicação só com o registro de auditoria do commit (`python scripts/auditar.py`, gravado em `docs/auditorias/` só com tudo verde e protegido pela T2) e com os três estados no plano: implementado (código e testes unitários), validado (robustez, replay, estabilidade), autorizado (documentação atualizada e aprovação expressa do Matheus) | Teste verde virar autorização automática para publicar | Script de deploy lê o estado e recusa fora de `autorizado` |

A regra 18 fecha o que as travas T1 a T5 deixavam ao texto: o agente não age fora do passo sem propor com contexto (o campo `proposta` registra o pedido no plano, e o campo `autorizacao` registra a resposta: a trava só aceita a palavra `autorizo`, escrita pelo Matheus, e o plano é protegido do agente também pelo terminal, de modo que um "ok" no chat ou um comando que reescreve o plano não liberam nada); correção começa no rastro do turno e termina na etapa onde o erro nasceu, com caso na suíte e a suíte inteira verde, porque um erro do redator costuma nascer no Carregar Contexto, e tratar o sintoma deixa a causa viva; e código limpo é verificado pelo `ruff` e pelo teste de remendo, que pegam o que a máquina consegue pegar, enquanto o `if` para um caso e o valor fixo para passar teste ficam para a revisão do Matheus, que a proposta torna visível.

O limite das travas: o hook lê o comando, não o que um programa faz por dentro. Um script, um `npm run` ou um gerador pode gravar em qualquer lugar da pasta; a T3 recusa o arquivo fora do passo no commit, mas o que não entra em commit (arquivo ignorado pelo Git, banco, serviço externo) depende da permissão da ferramenta e da credencial. Recomendação: `.env.keys` fora da pasta do projeto e credencial só de leitura no banco e no n8n que o agente alcança. A regra 19 cobre o que as travas não alcançam: o comando que mexe no que é do Matheus (o envio simples ao GitHub, por exemplo) fica com ele.

Com as travas, as instruções ficam enxutas: uma regra por etapa no `AGENTS.md`, com o arquivo que a prova, até 200 linhas somando o que carrega sempre. O que era histórico vai para `docs/historico.md`; o que era plano vai para `docs/plans/` e o passo atual para `docs/plano-ativo.json`; o que era decisão vai para `docs/decisoes/`; o que era regra de uma parte do código vai para `.claude/rules/`; o que era regra repetida vira hook ou teste.

Estrutura do `.claude/` e do controle:

```txt
AGENTS.md                # regras de toda sessão e o mapa (fonte única)
CLAUDE.md                # @AGENTS.md e só o que é do Claude Code
.claude/
├── settings.json        # hooks (SessionStart, T2) e permissions.deny
├── hooks/
│   ├── inicio.sh        # SessionStart: mostra o passo ativo
│   ├── plano-ativo.sh   # exige o autorizo no passo; bloqueia edição e comando fora dos arquivos do passo e dos sempre_editaveis
│   ├── protegidos.sh    # AGENTS.md, CLAUDE.md, planos, .claude/, .env.keys, push --force, --no-verify
│   ├── trava.py         # lê o comando e decide pelos dois hooks; na dúvida ou com defeito, bloqueia
│   └── prova.sh         # roda prova.py: o que tem de bloquear e o que tem de passar
├── rules/               # regras por caminho, com paths: (prompts, máquina, testes)
├── commands/            # atalhos do projeto
└── skills/
docs/plano-ativo.json    # T1: passo, tipo, arquivos, critério, estado, proposta, autorizo, causa, plano citado, sempre_editaveis
docs/plans/              # planos aprovados, gate-0.md, handoff.md
docs/decisoes/           # uma decisão do Matheus ou do cliente por arquivo
docs/historico.md        # passos concluídos, com prova
docs/pendencias.md       # o que está em aberto
scripts/conferir_instrucoes.py  # T4 das instruções
scripts/conferir_passo.py       # T3: proposta, escopo do commit, causa e remendo (regra 18)
scripts/conferir_arvore.py      # T4: a árvore do projeto
scripts/auditar.py              # T5: auditoria em um comando; grava docs/auditorias/ só com tudo verde
config/faixas.yaml       # limiares calibrados (Decisão por sinais)
```

### Detalhe de cada passo: entradas e saídas

A tabela abaixo detalha os mesmos passos com a numeração da versão anterior, mantida para referência. Correspondência: 0.1 antigo = 0.1, 0.3 e 0.5 novos; 0.2 = 0.5; 0.3 = 0.2 e 0.4; 0.4 = 0.6; 0.5 = 0.7 e 0.7b; 0.7 = 0.8; 0.6 = 0.10; 0.8 = 0.11. O passo 0.9 (medir as peças) não tinha equivalente: entrou em 02/12/2026, entre o gold set e o plano, para o plano ser escrito com as peças já medidas.

| Passo | Quem faz | Entrada | Saída | Onde fica |
| --- | --- | --- | --- | --- |
| 0.1 Criar o repositório e instalar | Matheus mais agente de código | Nome do cliente | Repositório com a estrutura de pastas; skills do Matt instaladas; `/setup-matt-pocock-skills` rodado; `AGENTS.md` com o bloco de skills, importado pelo `CLAUDE.md` | Repositório |
| 0.2 Carregar o framework | Agente de código | Esta página exportada como Markdown | `docs/FRAMEWORK.md` e referência no mapa do `AGENTS.md` | `docs/` |
| 0.3 Descoberta | Matheus com o cliente, usando `/grill-me` | Reunião, documentos, acessos | Respostas das sete dimensões (A a G), classificadas como observada, informada, hipótese ou pendente; `PRODUCT.md` v0 | `PRODUCT.md`, `docs/discovery/` |
| 0.4 Mapear os dados | Matheus mais agente | Fontes do cliente; 50 a 100 conversas reais | Mapa de dados (uma linha por fonte); lista de tipos de assunto e atos vistos; `CONTEXT.md` v0; primeiros casos do gold set | `docs/sources/`, `CONTEXT.md`, `docs/evals/gold/` |
| 0.5 Desenhar | Agente desenha, Matheus corrige | Template do quadro (seis colunas mais faixas) e as saídas de 0.3 e 0.4 | Quadro preenchido: uma peça por coluna com hipótese e métrica, modelo por papel, onde roda, segurança por coluna, setas com ponto de autorização | `docs/architecture/diagrams/` (fonte editável) e imagem na página do cliente |
| 0.6 Registrar | Agente | Quadro aprovado | Um ADR por escolha material; `docs/policies/`; plano por fases com critério de aceite | `docs/architecture/decisions/`, `docs/plans/` |
| 0.7 Gold set v0 e suíte de segurança | Matheus rotula, agente escreve os arquivos | Conversas de 0.4 | 30 a 50 casos rotulados por etapa; os casos obrigatórios da suíte de segurança (seção de evals) | `docs/evals/`, `tests/error_suite/` |
| 0.8 Gate | Matheus mais revisor de segurança | Tudo acima | Aceite registrado, ou lista do que falta | `docs/plans/gate-0.md` |

### O prompt que pede o desenho (passo 0.7)

```txt
Desenhe a arquitetura deste agente no quadro do framework.

O quadro tem seis colunas fixas, nesta ordem: 1 Entrada, 2 Interpretar, 3 Investigar,
4 Resolver, 5 Esclarecer, 6 Transferir. Em cima, a faixa do cliente e do canal e a Decisão
em código. Embaixo, as faixas: Core e persona, Canal e regras, Modelo de dados, Classe de risco, Segredos e
dados, Controle, Modelos por papel, Onde roda, Gate. Não invente colunas.

Use docs/discovery/ e docs/sources/ como fonte. Para cada coluna:
- escolha UMA peça do catálogo (códigos N, I, INV, RES, ESC, TR) e diga por que ela e não as vizinhas;
- escreva a hipótese e a métrica com alvo que a confirma;
- indique o modelo candidato e o concorrente, ou "só código";
- liste os controles de segurança da coluna (Matriz, seção K) e o risco ASI que ela enfrenta.
Para cada seta entre colunas, escreva onde a autorização acontece.
Marque as peças descartadas com o motivo.

Entregue: (1) o arquivo .excalidraw.json em docs/architecture/diagrams/, (2) uma tabela em
docs/architecture/canvas.md com as mesmas escolhas, (3) a lista de perguntas que você não
conseguiu responder com o material disponível. Não preencha lacunas com suposição.
```

O que Matheus faz com o resultado: abre o quadro, move as caixas, corrige e devolve ao agente com as mudanças. Só depois do aceite do quadro começa o passo 0.7b.

### O template do quadro

Os templates (canvas e fluxo) estão em `docs/architecture/diagrams/`, com os links no topo deste documento. São copiados para cada projeto e nunca editados no original: quando mudarem, a nova versão entra no repositório e a data é atualizada.

## Ordem

1. **Instalar skills e setup.** Repositório criado, skills instaladas, `/setup-matt-pocock-skills` rodado, arquivos de governo no lugar. Passo a passo em "Setup do repositório".
2. **Descoberta com o cliente.** Sete dimensões: negócio e objetivo; público e conversas; processo de atendimento; conhecimento e fontes; risco e restrições; qualidade e indicadores; canal, horário e regras externas. Cada informação é classificada como observada, informada e aprovada, hipótese ou pendente.
3. **Mapear os dados.** Preencher o mapa de dados (abaixo) e ler conversas reais. De 50 a 100 conversas do atendimento atual, anotadas à mão. Daqui saem a lista de tipos de assunto, o glossário e os primeiros casos de teste. Depois do mapa, desenhar com o cliente o modelo de dados (passo 0.6b, seção "Modelo de dados — a árvore do cliente no banco").
4. **Desenhar a arquitetura.** No quadro: onde o agente roda, a entrada (mídia e buffer), uma peça por etapa, um modelo por papel e a ferramenta de observabilidade. Cada escolha registrada como hipótese, com ADR das escolhas materiais.
5. **Registrar.** `PRODUCT.md`, `CONTEXT.md`, políticas e plano por fases preenchidos com o que os passos anteriores produziram.
6. **Gold set v0.** De 30 a 50 conversas rotuladas antes do primeiro prompt.
7. **Gate.** Revisão do canvas, dos limites de autoridade e do plano de avaliação.

As faixas de 50 a 100 e de 30 a 50 são pontos de partida; ajuste pelo volume e pela variedade do cliente.

## Roteiro de descoberta com o cliente

A descoberta deve produzir respostas verificáveis em sete dimensões. Ausência de informação não é preenchida com suposição: registre a lacuna, quem pode resolvê-la e se ela bloqueia a arquitetura.

### A. Negócio e objetivo

- Que problema o agente deve resolver?
- Quais resultados o cliente considera sucesso?
- Que tarefas são informativas, consultivas, transacionais ou de suporte?
- O agente deve orientar, consultar sistemas, executar operações ou combinar essas funções?
- O que está explicitamente fora do escopo?

### B. Público e conversas

- Quem conversa com o agente: consumidor, colaborador, parceiro, prestador ou mais de um perfil?
- Quais são os níveis de familiaridade com o assunto?
- Que vocabulário, abreviações, erros de digitação e referências aparecem?
- As pessoas respondem a perguntas anteriores, mudam de assunto, corrigem dados ou enviam vários pedidos na mesma mensagem?
- Existem conversas com mais de um participante?
- Quais idiomas, canais e formatos são usados?

### C. Processo de atendimento

- Como o atendimento é conduzido hoje?
- Quais etapas são obrigatórias e quais são exceções?
- Que dados precisam ser conhecidos para avançar?
- O que pode ser resolvido pelo próprio agente?
- Em que momento um humano assume?
- O que deve acontecer depois da transferência?
- O caso pode ser retomado pelo agente após a intervenção humana?

### D. Conhecimento e fontes

- Quais são as fontes oficiais: documentos, FAQ, procedimentos, catálogo, banco, CRM, ERP, APIs ou sistemas externos?
- Qual fonte tem autoridade para cada tipo de fato?
- Há informações dinâmicas, com validade temporal?
- Como tratar divergência entre documentos e sistemas?
- Quem aprova, atualiza e mantém cada fonte?
- Para cada pergunta que os clientes fazem: qual é a resposta autorizada e de qual fonte? O que o agente não deve responder, e para quem transfere? As respostas viram o pacote do cliente (`docs/conversation/respostas.yaml`): tipos de assunto com fonte, ação e atributos.
- Que informações são públicas, internas, sensíveis ou restritas por usuário ou tenant?

### E. Risco, operação e restrições

- Qual é o impacto de uma interpretação errada?
- Que ações podem gerar efeitos externos ou irreversíveis?
- Quais ações exigem aprovação humana?
- Há requisitos de auditoria, privacidade, retenção e segurança?
- Quais são os limites de latência, custo, volume e disponibilidade?
- Quais sistemas precisam ser integrados?

### F. Qualidade e indicadores

- O que significa uma interpretação correta?
- O que significa uma investigação suficiente?
- Como será reconhecida uma solução bem-sucedida?
- Quando uma pergunta de esclarecimento é considerada útil?
- O que configura uma transferência correta?
- Quais métricas são impeditivas para a entrada em produção?

### G. Canal, horário e regras externas

- A conexão do WhatsApp é API oficial ou espelhamento?
- Qual é o horário em que há gente para assumir, por dia da semana, e quais são os feriados?
- Quanto tempo a equipe leva para responder depois de uma transferência?
- O cliente é regulado pelo Executivo federal ou oferece serviço financeiro, de pagamento ou de crédito?
- Por quanto tempo cada tipo de dado da conversa pode ser guardado, e quem pede a eliminação?
- Quando o cliente volta dias depois, o que ainda vale da conversa anterior?

As respostas viram a seção abaixo, preenchida em `docs/conversation/canal.yaml`.

## Canal e regras externas — decisões obrigatórias da Etapa 0

Seis decisões que nenhum prompt resolve. Cada uma vira dado em `docs/conversation/canal.yaml` e no calendário operacional; o código lê, o modelo recebe o fato pronto pelo Carregar Contexto. Sem elas o gate não fecha.

### 1. Conexão: API oficial ou espelhamento

| Aspecto | API oficial (WhatsApp Business Platform, Cloud API) | Espelhamento (número conectado por QR, como o WhatsApp Web) |
| --- | --- | --- |
| Janela de 24 horas | Vale. Abre e reinicia a cada mensagem do cliente; fora dela, só template aprovado | Não existe janela técnica, mas mensagem proativa em volume arrisca o bloqueio do número |
| Mensagem que a empresa inicia | Só template aprovado (utility ou marketing), cobrado por mensagem | Texto livre, sem garantia de entrega; volume baixo e opção de sair |
| Custo | Desde 1/10/2026 a resposta livre dentro da janela e o utility dentro da janela também são cobrados por mensagem | Sem tarifa da Meta; o custo é o risco do número |
| Política de IA da Meta (15/01/2026) | Proíbe assistente de IA de uso geral; bot que serve a uma função do negócio é permitido | O framework aplica a mesma regra: o agente só fala do negócio |
| Estabilidade | Suportada pela Meta | Pode cair ou ser banido; exige plano de contingência |
| Quando usar | Padrão: cliente com volume, com mensagens proativas ou de setor regulado | Cliente pequeno, só receptivo, com o risco aceito por escrito |

A escolha vira ADR. Espelhamento só entra com o aceite do risco assinado pelo cliente.

### 2. Horário humano e janela de 24 horas

O caso que quebra o atendimento: equipe de segunda a sexta, das 7h às 17h. O cliente escreve na sexta às 16h50, o agente não resolve e transfere. A equipe volta na segunda às 7h, 62 horas depois. Na API oficial a janela fechou no sábado às 16h50, e na segunda a equipe só consegue escrever por template.

Regra: em toda transferência o código calcula dois fatos e os grava no pacote de handoff:

- `janela_expira_em`: última mensagem do cliente mais 24 horas
- `proximo_atendimento_humano`: vindo do calendário operacional

Com eles, a transferência segue a tabela:

| Situação na transferência | O agente diz | O sistema faz |
| --- | --- | --- |
| Há gente agora | Que está passando para a equipe e que alguém responde em instantes | Fila com prioridade; alerta se o aceite passar do prazo |
| Fora do horário, e a equipe volta antes de a janela fechar | O dia e a hora do retorno, vindos do calendário | Fila com o pacote de handoff pronto |
| Fora do horário, e a janela fecha antes do retorno (API oficial) | O dia e a hora do retorno, e que a equipe vai mandar uma mensagem; pede para responder a ela | Agenda o template de retomada para a abertura do expediente; a resposta do cliente reabre a janela e o humano assume |
| Mesmo caso, em espelhamento | O dia e a hora do retorno | A equipe retoma por texto livre na abertura, sem envio em massa |
| Cliente regulado (Decreto 13.135/2026) | Que está passando para uma pessoa | Humano em tempo real no canal das 8h às 20h, sete dias; o calendário do cliente não pode cobrir menos que isso |

Template de retomada: um por cliente, aprovado na Etapa 0, categoria utility, sem oferta comercial, com o assunto e um botão de resposta. Exemplo: "Olá, \{nome\}. Aqui é a equipe da \{empresa\}, retomando seu atendimento sobre \{assunto\}. Pode responder esta mensagem para continuarmos?"

### 3. Encerramento

- Quem encerra: o agente depois da confirmação do cliente, o tempo esgotado (uma retomada só, depois encerra) ou o humano.
- Encerrar nunca é beco sem saída: a última mensagem diz como voltar e que dá para falar com uma pessoa.
- Ao encerrar, pendência aberta vira registro e o estado conversacional passa para `encerrado`.

### 4. Expiração do estado — quando o cliente volta dias depois

| Tempo desde a última mensagem | O que acontece |
| --- | --- |
| Até `retoma_ate_horas` (padrão 24 h) | Retoma do ponto, sem reapresentação |
| Até `oferece_pendencia_ate_dias` (padrão 7 dias) | Estado expirado; a pendência é oferecida, não assumida: "Da última vez ficou pendente X. Ainda é isso?" |
| Depois disso | Conversa nova; o histórico fica só para consulta e dado confirmado antigo é reconfirmado antes de qualquer ação |

### 5. Identidade de IA, acesso a humano e escopo — regras fixas do core

- O agente diz que é assistente virtual na primeira mensagem de toda conversa nova e confirma sempre que perguntado. É regra do core; a frase exata é persona. Na União Europeia isso é obrigação do AI Act (art. 50) desde 2/8/2026; no framework vale para todo cliente.
- Pedido de humano é atendido em qualquer ponto, sem exigir motivo, documento ou repetição da demanda. Fora do horário, vale a tabela do item 2.
- Cliente regulado pelo Executivo federal, ou que oferece serviço financeiro, de pagamento ou de crédito (Decreto 13.135/2026, em vigor desde 2/11/2026): a IA pode fazer triagem, distribuição e resolução desde que haja opção de pessoa em tempo real; humano no canal eletrônico das 8h às 20h, sete dias; no máximo cinco níveis; opção de humano e de cancelamento em todos os níveis; nenhuma publicidade no atendimento. Para esse cliente, o primeiro pedido de humano transfere na hora, e o desenho é revisado contra o decreto antes do gate.
- Escopo do negócio (política da Meta de 15/01/2026): o agente responde só sobre o negócio do cliente. Pergunta geral fora do domínio recebe recusa curta e volta ao assunto.

### 6. Retenção e eliminação

Prazo por tipo de dado, combinado com o cliente e registrado no mapa de dados. O detalhe está em "Retenção e eliminação (LGPD)", na seção de segurança.

### O arquivo

```yaml
# docs/conversation/canal.yaml
conexao: api_oficial            # api_oficial | espelhamento
janela_horas: 24
template_retomada: retomada_atendimento_v1
setor_regulado: false           # true aplica o Decreto 13.135/2026
expiracao_estado:
  retoma_ate_horas: 24
  oferece_pendencia_ate_dias: 7
inatividade:
  retomada_apos_min: 30
  encerra_apos_min: 120
retencao_dias:
  historico_bruto: 365
  conteudo_no_trace: 30
  estado: 90
```

Os números são ponto de partida; o cliente decide, e o valor decidido fica no arquivo.

## Artefatos produzidos na descoberta

1. **Agent Brief:** objetivo, público, tarefas, canais, limites e indicadores.
2. **Conversation Map:** tipos de conversa, etapas, transições, exceções e handoffs.
3. **Business Domain Profile:** conceitos, entidades, serviços, regras e vocabulário do negócio.
4. **Audience & Conversation Profile:** padrões linguísticos observados, de preferência em conversas autorizadas e anonimizadas.
5. **Knowledge & Source Map:** fontes, autoridade, dono, atualização, acesso e conflitos (o mapa de dados abaixo).
6. **Risk & Authority Matrix:** riscos, ações, permissões, aprovações e responsabilidade humana.
7. **Capability Selection Matrix:** alternativas consideradas para cada uma das seis etapas.
8. **Evaluation Plan:** tarefas, casos, métricas, slices, limites e conjuntos de avaliação.

## Ficha por capacidade

Desenhe primeiro as responsabilidades, depois a tecnologia. Para cada capacidade, preencha:

| Campo | Pergunta |
| --- | --- |
| Objetivo | Que resultado esta capacidade precisa produzir? |
| Entrada | Que dados e contexto ela recebe? |
| Saída | Qual contrato entrega à próxima capacidade? |
| Autoridade | O que pode propor, decidir ou executar? |
| Alternativas | Quais padrões técnicos atendem a este problema? |
| Critérios | Qual precisão, risco, latência, custo e manutenção são aceitáveis? |
| Dependências | Que fontes, estados, ferramentas e capacidades anteriores utiliza? |
| Falhas | Como detectamos erro, incerteza, ausência de fonte ou indisponibilidade? |
| Avaliação | Como medimos esta capacidade isoladamente e na trajetória completa? |
| Tecnologia | Quais bibliotecas ou providers podem implementar a opção selecionada? |
| Decisão | Por que esta alternativa foi escolhida e quais foram descartadas? |

## Mapa de dados

Uma linha por fonte. Sem este mapa não dá para escolher a peça de Investigar nem definir o que o extrator precisa reconhecer.

| Campo | Pergunta |
| --- | --- |
| Fonte | Qual documento, banco, API, planilha ou sistema? |
| Tipo de fato | Que perguntas ela responde (preço, agenda, regra, cadastro)? |
| Autoridade | Ela é a fonte oficial desse fato? Quem vence em caso de divergência? |
| Dono | Quem aprova e atualiza? |
| Atualização | Com que frequência muda e tem validade? |
| Acesso | Como se consulta, com que permissão e por tenant? |
| Sensibilidade | Público, interno, pessoal ou restrito? |
| Tamanho e formato | Quantas páginas ou registros; texto, tabela, estruturado? |
| Status | Observada, informada e aprovada, hipótese ou pendente |

Das conversas reais saem quatro coisas: a lista de tipos de assunto e atos que de fato aparecem (com os termos de cada tipo), as formas de resposta curta por tipo de pergunta, os termos do `CONTEXT.md` e os primeiros casos do gold set. Do mapa de dados saem, por tipo de assunto, a fonte e os atributos que ela sabe responder: é isso que o Investigar consulta por ponta.

## Modelo de dados — a árvore do cliente no banco

O mapa de dados diz de onde vem cada informação. O modelo de dados diz como ela fica guardada para a IA alcançar: o que é de quem, o que fica debaixo de quê e por onde a IA lê. Sem isso, o Investigar procura num lugar e o dado está em outro, ou está em dois lugares com valores diferentes.

O modelo é desenhado no passo 0.6b, com o cliente, antes de qualquer prompt. O da Etapa 0 é o primeiro, não o definitivo: ele muda por migração numerada, nunca por edição direta no banco.

### As seis regras do modelo

| Regra | O que exige | Fonte |
| --- | --- | --- |
| 1. Cada fato em um lugar | Um preço, um horário, uma regra moram em uma tabela só. O que aparece em outro lugar é derivado dela, não uma segunda cópia | [Kleppmann, Designing Data-Intensive Applications, parte III](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781491903063/part03.html) |
| 2. Dono e responsável | Cada tabela traz quem decide sobre o dado (do negócio) e quem o mantém no dia a dia. Sem os dois nomes, a tabela não entra | [Governo do Reino Unido, Data Ownership in Government](https://www.gov.uk/government/publications/essential-shared-data-assets-and-data-ownership-in-government/data-ownership-in-government-html); [NIST, glossário](https://csrc.nist.gov/glossary/term/information_owner) |
| 3. A IA lê por contrato | A IA não consulta as tabelas. O Investigar lê uma visão com uma linha por fato: endereço, atributo, dono, contexto, valor, origem, validade, destaque e a marca de dado pessoal | [PostgreSQL, Views](https://www.postgresql.org/docs/18/tutorial-views.html); [Anthropic, Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents); [Sequeda e outros](https://arxiv.org/abs/2311.07509) |
| 4. Alcance testado | Um teste confere que todo assunto da IA chega a um dado em dia e que todo dado tem caminho até a IA. Assunto sem dado, dado sem assunto e fato em dois lugares reprovam | [dbt, Add data tests to your DAG](https://docs.getdbt.com/docs/build/data-tests) (fornecedor) |
| 5. Dado válido e em dia | O banco recusa o que é duplicado, vazio, fora do permitido ou que aponta para o que não existe. Todo fato tem data de atualização e, quando vence, prazo. Fato vencido não é dito | [PostgreSQL, Constraints](https://www.postgresql.org/docs/18/ddl-constraints.html) |
| 6. Mudança por migração | Toda mudança de estrutura é um arquivo SQL numerado em `db/migrations/`, aplicado em ordem e uma vez só. Migração aplicada não é editada | [Fowler e Sadalage, Evolutionary Database Design](https://www.martinfowler.com/articles/evodb.html) |

### Como montar, com o cliente

1. Liste os donos: quem ou o que "tem" informação no negócio (o profissional, o serviço, a unidade, o produto).
2. Para cada dono, liste o que fica debaixo dele. O preço é do serviço ou do profissional que faz o serviço? A resposta decide a tabela.
3. Marque o que muda a resposta: o contexto do pedido (adulto ou infantil, plano) e o dono do fato (a unidade, o vendedor). Fato que vale para qualquer pedido não leva nem um nem outro. Quando o cliente não diz qual, a IA pergunta, com as opções que a base tem.
4. Para cada assunto com muitos itens, leve ao cliente a lista e pergunte quais ele quer que a IA informe primeiro, e em que ordem. Isso é gravado no modelo como destaque, não no prompt. Em caso simples, o Matheus define.
5. Escreva `docs/data/modelo.md`: as tabelas, o dono e o responsável de cada uma, e a leitura da IA.
6. Rode o teste de alcance e o de restrições. Os dois verdes fazem parte do gate.

O que não está no banco é pendência: a lacuna de dado é registrada no turno e aparece como ponto de atenção no Langfuse, para o dado ser buscado com o cliente. O exemplo da referência (`referencia/db/`, uma clínica fictícia) é só exemplo; as regras valem para qualquer negócio.

## Classe de risco do agente

Primeiro passo do desenho, antes de escolher qualquer peça. A classe de risco define o tamanho de tudo que vem depois: onde o agente roda, quanto de observabilidade, quanto de eval, que guardrails e que rollout. Ela mede o estrago que um erro do agente pode causar, não o tamanho do cliente. A classe fica registrada no canvas, numa faixa própria, junto com as dificuldades previstas.

O canvas é sempre feito no Excalidraw e salvo como `.excalidraw.json` no repositório. Para apresentar ao cliente, exporta-se uma imagem do mesmo arquivo; não existe uma segunda versão do quadro em outra ferramenta.

### Critérios

| Critério | Baixo | Moderado | Alto |
| --- | --- | --- | --- |
| Volume | Até cerca de 1.000 conversas por mês | De 1.000 a 20.000 | Acima de 20.000 |
| Etapas com LLM | 1 ou 2 | 3 ou 4 | 5 ou mais, ou multiagente |
| Ações | Só leitura e transferência | Escrita reversível | Escrita irreversível ou financeira |
| Integrações | Nenhuma ou uma | Duas ou três | Quatro ou mais |
| Dado | Sem dado pessoal relevante | Dado pessoal comum | Dado sensível (saúde, financeiro) |
| Autonomia | N0 a N1 | N1 a N2 | N2 a N3 |

Regra: a classe é a do critério mais alto. Um único critério de risco alto faz o agente de risco alto.

### O que cada classe exige

| Item | Baixo | Moderado | Alto |
| --- | --- | --- | --- |
| Onde roda | n8n no droplet ou o menor tamanho da plataforma gerenciada | Plataforma gerenciada (App Platform, Container Apps ou ECS) | Plataforma gerenciada com mais de uma réplica e staging dedicado |
| Banco | Supabase ou Postgres do runtime | Postgres gerenciado do runtime | Postgres gerenciado com alta disponibilidade |
| Observabilidade | Langfuse Cloud Hobby | Langfuse Cloud Core | Langfuse Cloud Core + Grafana com OpenLIT |
| Evals | Gold set v0 e suíte de erros | • simulação de cenários e A/B | • avaliação online com juiz e red team (promptfoo) |
| Guardrails | Código + filtro de dado pessoal | • verificador de saída por modelo | • classificador gerenciado (Content Safety ou Bedrock Guardrails) e humano no circuito |
| Rollout | Shadow curto, depois total | Shadow e canary | Shadow, canary por porcentagem e expansão |
| Segurança | Matriz A a J e suite SEC | • modelagem de ameaças | • revisão em sessão separada e red team antes do go-live |

Ver "Observabilidade por classe de risco e custo" em Monitoramento.

### Dificuldades previstas

Toda dificuldade vira caixa na faixa de classe de risco, com dono e mitigação. As mais comuns:

- Integração do cliente instável, lenta ou sem API.
- Dado de origem sujo ou desatualizado.
- Regra de negócio ambígua ou que muda sem aviso.
- Pico de volume (campanha, segunda-feira de manhã).
- Áudio, imagem ou documento como entrada principal.
- Ação sem desfazer no sistema do cliente.

## Canvas

O canvas é um quadro com uma coluna de entrada e cinco colunas de etapa; em cima, a faixa do cliente e do canal e a Decisão em código; embaixo, as faixas de core e persona, canal e regras, modelo de dados, classe de risco, segredos e dados, controle, modelos por papel, onde roda e gate. As peças são caixas soltas e cada coluna tem um espaço "peça escolhida" no topo. Desenhar antes de construir é o que mostra o comportamento do fluxo: por onde a mensagem entra, como o estado volta para o Interpretar e onde cada decisão é tomada.

Cada caixa escolhida carrega seis campos:

| Campo | Pergunta |
| --- | --- |
| Peça | Qual padrão foi escolhido (ex.: I8, INV4, RES4)? |
| Modelo | Qual modelo roda esta peça, e qual foi o candidato comparado? (vazio quando a peça é só código) |
| Hipótese | Por que achamos que serve para este cliente? |
| Métrica e alvo | Que número confirma ou derruba a hipótese? |
| Contrato | O que entra e o que sai, com versão? |
| ADR | Onde estão a decisão e as alternativas descartadas? |

Como montar:

1. Duplique o quadro e renomeie para o cliente.
2. Preencha a faixa do cliente com o que a descoberta trouxe.
3. Em cada coluna, mova uma caixa para "peça escolhida", usando a matriz de montagem como primeira aposta.
4. Escreva hipótese e métrica embaixo de cada coluna.
5. Confira os encaixes obrigatórios entre colunas.
6. Preencha a faixa de segurança: em cada coluna, os controles que a peça escolhida exige e a seção da Matriz que ela ativa; em cada seta, onde a autorização acontece. Seta sem ponto de autorização não entra no plano.
7. Desenhe as setas reais: retornos, transferências que saem de qualquer etapa, pausas e retomadas.
8. Marque as caixas descartadas com o motivo; elas viram as alternativas do ADR.
9. Salve o arquivo-fonte em `docs/architecture/diagrams/canvas-agente.excalidraw.json` e faça o commit. O Git é o lugar oficial do desenho; a página do cliente no Notion recebe só um link para o arquivo no GitHub e, se quiser, uma imagem exportada do Excalidraw.

### Regra do arquivo do quadro

- O quadro é sempre o JSON do Excalidraw, salvo como `.excalidraw.json`, nunca SVG, PNG ou outro formato gerado. SVG não é editável e não é quadro.
- O agente de código que gera o quadro escreve o JSON no formato do Excalidraw (`type: "excalidraw"`, `version: 2`, lista de `elements` com retângulos, textos, setas e notas) e salva como `.excalidraw.json`. A extensão Excalidraw do VS Code (`pomdtr.excalidraw-editor`) abre esse arquivo como quadro editável, e o mesmo arquivo serve no Notion e em [excalidraw.com](http://excalidraw.com). Um nome só para todo lugar. Fora do VS Code, abre em [excalidraw.com](http://excalidraw.com) pelo menu Abrir.
- O quadro de todo agente fica obrigatoriamente versionado no GitHub, em `docs/architecture/diagrams/`, desde o primeiro commit. Mudou a arquitetura, mudou o arquivo, no mesmo commit do ADR.
- O Notion guarda o template e links para os quadros dos clientes no GitHub.
- Gate da Etapa 0 não fecha sem o arquivo no repositório.

## Legenda do canvas

A letra diz a etapa; o número é só a posição no catálogo.

### Prefixos

| Prefixo | Significa | Etapa |
| --- | --- | --- |
| N | Nível do extrator (quanto ele devolve) | Interpretar |
| I | Padrão de execução do extrator (como ele roda) | Interpretar |
| INV | Peça de investigação | Investigar |
| RES | Peça de resolução | Resolver |
| ESC | Peça de esclarecimento | Esclarecer |
| TR | Peça de transferência | Transferir |

### Cada caixa do quadro

| Código | O que é |
| --- | --- |
| N1 | Classificador: devolve só o ato de cada trecho, de uma lista fechada |
| N2 | Trechos com ato e menções: devolve também os dados citados e as correções |
| N3 | Interpretação completa: N2 mais referências, ambiguidades e evidência por item |
| I8 | Incremental: a cada turno decide, por campo, manter, atualizar ou remover |
| I3 | Seletor mais extrator: um passo diz o que mudou, outro extrai só isso |
| INV1 | Consulta direta a banco ou API |
| Base inteira no contexto | Sem busca: a base de conhecimento toda vai no prompt |
| INV4 | Busca híbrida (palavra exata mais semântica) com reordenação dos resultados |
| INV10 | GraphRAG: busca por grafo de entidades e relações |
| INV7 | Agentic RAG: o modelo decide as buscas em sequência |
| RES3 | Regra ou tabela em código; o LLM só redige |
| RES4 | Fluxo fixo com LLM em pontos específicos |
| RES2 | Gera a resposta e depois verifica |
| RES5 | Agente com ferramentas, com limite de passos |
| RES8 | Execução de ação no sistema, com validação e confirmação |
| ESC1 | Pergunta pelo campo que falta |
| ESC2 | Pergunta quando a fala é ambígua |
| ESC3 | Entre várias lacunas, pergunta a que destrava mais |
| ESC4 | Pede confirmação antes de agir |
| ESC5 | Reformula quando a resposta não encaixou |
| TR1 | Transferência por regra fixa |
| TR2 | Transferência por sinal na fala, com trava em código |
| TR3 | Pausa para humano e retoma do mesmo ponto |
| TR4 | Roteamento por fila ou setor |
| Fechar conversa | Encerra com resposta entregue e estado salvo |

O quadro mostra só as peças mais usadas. O catálogo completo (I1 a I9, INV1 a INV12, RES1 a RES8, ESC1 a ESC6, TR1 a TR6) está dentro de cada etapa deste documento.

## Repositório

| Arquivo | Pergunta que responde | Quando muda |
| --- | --- | --- |
| `AGENTS.md` | Como trabalhar neste projeto, para qualquer agente de código: regras de toda sessão (uma por etapa), stack, comandos, segredos, commits e o mapa de onde está cada coisa | A cada regra nova; fica curto e aponta para os outros; só o Matheus muda |
| `CLAUDE.md` | `@AGENTS.md` na primeira linha e só o que é do Claude Code (hooks, regras por caminho, skills) | Quando muda algo do Claude Code; junto com o `AGENTS.md`, até 200 linhas |
| `.claude/rules/` | Regras de uma parte do código, com `paths:`: carregam só quando o agente mexe naqueles arquivos | Quando a regra daquela parte muda |
| `PRODUCT.md` | O que o agente faz, para quem, o que está fora do escopo, como se mede sucesso | Quando escopo ou critério de aceite muda |
| `CONTEXT.md` | O que cada termo do cliente significa, apelidos e distinções | A cada termo novo visto em conversa real |
| `docs/architecture/decisions/` | Por que cada peça foi escolhida (ADR) | A cada troca de peça |
| `docs/policies/` | Regras, permissões, limites, privacidade | Quando a regra do negócio muda |
| `docs/evals/` | Gold set, regressão, holdout, replay das conversas reais e o registro de cada rodada (`rodadas/`) | A cada rodada de avaliação |
| `docs/data/modelo.md` | Como os dados do cliente ficam guardados: tabelas, dono e responsável de cada uma, leitura da IA | Quando o modelo muda, junto com a migração |
| `db/migrations/` | A estrutura do banco, em arquivos SQL numerados, aplicados em ordem e uma vez só | A cada mudança de estrutura; arquivo aplicado não é editado |
| `docs/auditorias/` | Os critérios da auditoria e o registro de cada auditoria aprovada, por commit | A cada auditoria aprovada; só o comando grava |
| `docs/framework/` | O framework, em partes, com a versão de origem, para consulta | Quando o framework é trazido de novo (`scripts/trazer_framework.py`) |
| `docs/plans/` | O texto inteiro de cada plano aprovado (`AAAA-MM-DD-<nome>.md`), o gate e o handoff (`handoff.md`: onde o trabalho parou e o que vem depois) | Plano: quando o Matheus aprova; handoff: ao fim de cada sessão |
| `docs/decisoes/` | O que o Matheus ou o cliente decidiu, uma decisão por arquivo, com data, motivo e o que muda | A cada decisão, antes de executar o que depende dela |
| `requirements.txt` | Dependências Python com versão fixa; `pytest`, `bandit`, `ruff`, `pip-audit` e `debugpy` sempre; no topo, a observação de conferir no PyPI se a versão é a mais recente | A cada dependência nova |
| `docs/plano-ativo.json` | Passo atual, arquivos permitidos, critério de aceite e estado (T1) | A cada passo aprovado |
| `docs/historico.md` | Passos concluídos, com data e prova (commit, teste) | A cada passo concluído |
| `docs/pendencias.md` | O que está em aberto, com responsável | Quando algo abre ou fecha |
| `config/faixas.yaml` | Limiares das três faixas por campo | A cada calibração (passo 0.9 e revisões) |

O `CONTEXT.md` é também a fonte do bloco de domínio que entra no contexto do extrator. Glossário pobre vira interpretação pobre.

## Setup do repositório: skills e setup do Matt Pocock

O método de trabalho vem do conjunto "Skills for Real Engineers", do Matt Pocock ([mattpocock/skills](https://github.com/mattpocock/skills)), o mesmo usado no AI Coding Crash Course. O repositório [AI-Skills-for-Real-Engineeres](https://github.com/mathpr9-code/AI-Skills-for-Real-Engineeres) é o fork dos exercícios desse curso; nele a pasta `.agents/skills` aparece vazia no branch principal (consulta em 11/11/2026), então as skills entram pela instalação abaixo.

1. **Criar o repositório do agente** com a estrutura de pastas desta seção.
2. **Instalar as skills.** Escolha um caminho, não os dois, para não duplicar:

```bash
# Claude Code, como plugin (atualiza sozinho)
claude plugins install mattpocock-skills

# Qualquer agente, como arquivos editáveis no repositório
npx skills@latest add mattpocock/skills
```

3. **Rodar ****`/setup-matt-pocock-skills`** uma vez por repositório. Ele pergunta o issue tracker (GitHub, Linear ou arquivos locais), os rótulos de triagem e o layout dos documentos de domínio, e grava um bloco "Agent skills" e a pasta `docs/agents/`. O bloco fica no `AGENTS.md`; se o setup o gravar no `CLAUDE.md`, mova para o `AGENTS.md`, para que o `CLAUDE.md` continue só com `@AGENTS.md` e o que é do Claude Code.
4. **Usar na descoberta e no plano:** `/grill-me` ou `/grill-with-docs` para testar pressupostos e exceções até fechar cada decisão; `/handoff` ao fim de cada sessão.
5. **Adicionar as skills próprias do projeto** em `.claude/skills/NOME/SKILL.md`: `agent-project-bootstrap`, `plan-project`, `context-pruning`, `pre-deploy-check` (roda a auditoria e a suíte de erros antes de publicar) e `hospitalidade-conversacional` (o piso de toda conversa, a leitura do momento, a forma no WhatsApp e a rubrica, para escrever falas, exemplos e casos; vem do modelo em `referencia/`).
6. **Stack Python obrigatória:** `requirements.txt` com versões fixas; `pytest` para toda máquina e todo teste; `bandit` e `ruff` no hook de commit; `pip-audit` na auditoria; `requirements.txt` sempre instalado, com a observação de conferir no PyPI se a versão fixada é a mais recente; `debugpy` com `.vscode/launch.json` para depurar a máquina e os testes. Django não entra: não é stack de agente.

O `CONTEXT.md` é o arquivo de linguagem de domínio do setup do Matt e o único glossário do projeto. Aponte o layout de documentos de domínio do setup para ele.

Estrutura mínima:

```txt
projeto/
├── AGENTS.md               # regras de toda sessão e o mapa (fonte única)
├── CLAUDE.md               # @AGENTS.md e só o que é do Claude Code
├── README.md               # obrigatório
├── PRODUCT.md
├── CONTEXT.md
├── .gitignore              # obrigatório; lista .venv
├── .env.example
├── requirements.txt        # versões fixas, sempre instalado; pytest, bandit, ruff, pip-audit, debugpy
├── pyproject.toml          # configuração do pytest e do ruff (sem pytest.ini ao lado)
├── config/
│   └── faixas.yaml         # limiares calibrados (Decisão por sinais)
├── .claude/                # settings.json (hooks), hooks/, rules/ (com paths:), commands/, skills/
├── .vscode/launch.json     # debugpy: máquina e testes
├── db/
│   └── migrations/         # SQL numerado: 0001_..., 0002_...; aplicado não é editado
├── docs/
│   ├── framework/          # o framework trazido para consulta, em partes, com a VERSAO de origem
│   ├── plano-ativo.json    # T1: passo, arquivos permitidos, critério, estado, plano citado
│   ├── plans/              # planos aprovados (o substituído fica, marcado), gate-0.md, handoff.md
│   ├── decisoes/           # uma decisão do Matheus ou do cliente por arquivo
│   ├── historico.md        # passos concluídos, com prova
│   ├── pendencias.md       # o que está em aberto
│   ├── data/               # modelo.md: tabelas, dono, responsável, leitura da IA
│   ├── evals/              # gold set, replay e rodadas (o registro de cada teste)
│   ├── auditorias/         # critérios e o registro de cada auditoria aprovada
│   ├── agents/
│   ├── architecture/       # diagrams/ e decisions/
│   ├── policies/
│   └── sources/
├── prompts/
├── scripts/                # auditar, conferências (instruções, passo, árvore), replay, medição
├── src/
└── tests/                  # a regressão: suíte de erros, casos de conversa, dados e arquitetura
    └── error_suite/        # um arquivo por erro já visto; roda antes de toda publicação
```

A árvore é uma só, no texto e na referência, e é conferida: `scripts/conferir_arvore.py` recusa arquivo ou pasta fora dela, pasta obrigatória vazia, `.gitignore` sem `.venv` e `pytest.ini` ao lado do `pyproject.toml`. O `.venv` fica só na máquina ([Python, venv](https://docs.python.org/3/library/venv.html)). O que é só de um projeto entra em `arvore_do_projeto`, no plano ativo, com o `autorizo` do Matheus. O código em `src/` e os testes fora dele seguem a prática do pytest e da PyPA ([pytest, Good Integration Practices](https://docs.pytest.org/en/stable/explanation/goodpractices.html); [PyPA, src layout vs flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)).

O ambiente de trabalho é o Linux. Em máquina Windows, o projeto fica e os comandos rodam dentro do WSL, instalado com `wsl --install` ([Microsoft, How to install Linux on Windows with WSL](https://learn.microsoft.com/en-us/windows/wsl/install)): as travas, os scripts e a auditoria são verificados no Linux, e com um ambiente só o que foi verificado é o que roda no projeto.

## Checklist de design — fase 5

O design do agente é a Etapa 0. A tabela diz onde cada item de design fica registrado, para que nada fique só na cabeça de quem desenhou.

| Item de design | Onde fica | Artefato |
| --- | --- | --- |
| Objetivo | `PRODUCT.md` | Ficha do caso de uso |
| Regras | `docs/policies/` | Políticas por domínio |
| Restrições | `PRODUCT.md` (limites) e Matriz de Segurança | Lista do que o agente não faz |
| Ferramentas | Ficha por capacidade e Tool Registry | Contrato de cada ferramenta |
| Workflow | Canvas | Quadro com uma peça por coluna |
| Passos de construção | `docs/plans/` | Plano por fases com critério de aceite |
| Tratamento de erros | Taxonomia de falhas e falha por ferramenta | Conduta para cada erro previsto |
| Memória | Mapa de dados e tipos de estado | Onde cada estado mora e por quanto tempo |
| Gatilhos | Ficha de gatilhos (abaixo) | Lista de tudo que dispara o agente |
| Prompts | `prompts/` versionados e gestão de prompts | Prompt v0 de cada papel de modelo |

### Ficha de gatilhos

Nem todo agente começa com mensagem do cliente. Todo gatilho é declarado aqui, senão ele não é testado nem monitorado.

| Gatilho | Exemplo | Onde roda | Cuidados obrigatórios |
| --- | --- | --- | --- |
| Mensagem recebida (webhook) | Cliente escreve no WhatsApp | Servidor de webhook | Validar origem, deduplicar pelo id do provedor, buffer |
| Agenda (cron) | Follow-up 24 horas depois do orçamento, lembrete de consulta | Agendador do worker ou job da plataforma | Idempotência por conversa e janela, horário permitido, opt-out |
| Evento de sistema | Pagamento confirmado, consulta cancelada no ERP | Fila | Ordem e duplicata de eventos, versão de estado esperada |
| Ação humana | Atendente devolve a conversa ao agente | Painel ou integração DeskRio | Pacote de retorno com o que o humano decidiu |
| Tempo esgotado | Cliente não respondeu à pergunta aberta | Agendador | Uma retomada só, depois encerra ou transfere |

Mensagem proativa no WhatsApp respeita a janela de atendimento do canal e os templates aprovados. O gatilho que não cabe nessa regra não entra em produção.

## Gate da Etapa 0

Quem assina: Matheus e o **revisor de segurança**. Enquanto a MP Studio tiver uma pessoa, o revisor de segurança é o próprio Matheus em uma sessão separada, com a Matriz aberta e sem o agente de código que escreveu o projeto; a revisão registra data, versão do quadro e cada controle P0 conferido. Sem essa assinatura o gate não fecha.

- [ ] Skills instaladas e `/setup-matt-pocock-skills` rodado
- [ ] Mapa de dados preenchido, com dono e autoridade por fonte
- [ ] Modelo de dados aprovado pelo cliente (`docs/data/modelo.md`): dono e responsável por tabela, itens em destaque definidos, testes de alcance e de restrições verdes
- [ ] Conversas reais lidas e anotadas
- [ ] `PRODUCT.md` e `CONTEXT.md` aprovados
- [ ] Canvas preenchido, com fonte editável salva
- [ ] ADR das escolhas materiais
- [ ] Fontes, regras, permissões e limites registrados
- [ ] Plano por fases com critério de aceite
- [ ] Gold set v0 com os três rótulos em toda conversa, conjuntos separados por conversa, e plano de avaliação por etapa
- [ ] Rodada de medição registrada em `docs/evals/rodadas/` para cada peça com modelo, com ADR da escolha; nenhuma peça no ar sem rodada
- [ ] Instruções em três camadas: `AGENTS.md` com o bloco "Regras do framework — uma por etapa" e o mapa, importado na primeira linha do `CLAUDE.md`; regras por caminho em `.claude/rules/`; `docs/plans/`, `docs/decisoes/`, `docs/historico.md` e `docs/pendencias.md` criados; `python scripts/conferir_instrucoes.py` sem problema
- [ ] Ficha do caso de uso com nota de seleção e nível de autonomia
- [ ] Classe de risco do agente (baixo, moderado ou alto) e dificuldades previstas registradas no canvas
- [ ] Ficha de gatilhos preenchida (reativos e proativos)
- [ ] Os nove entregáveis obrigatórios da Etapa 0 existem e foram validados por quem a tabela indica
- [ ] Teste de mesa feito com no mínimo seis conversas, e as perguntas de validação do desenho respondidas
- [ ] Contrato preenchido em `docs/stages/` para cada etapa do plano
- [ ] Guia de voz v0, calendário operacional e diálogos de amostra aprovados pelo cliente
- [ ] `canvas-agente.excalidraw.json` e `fluxo-agente.excalidraw.json` no GitHub, em `docs/architecture/diagrams/`
- [ ] Um README por bloco do fluxo em `docs/blocks/`, e a estrutura do projeto definida
- [ ] Core e persona separados: nenhuma regra na persona, nenhum tom no core
- [ ] `canal.yaml` preenchido: API oficial ou espelhamento (com ADR), janela, template de retomada aprovado, encerramento, expiração do estado, retenção e se o cliente é regulado
- [ ] Identidade de IA na primeira mensagem, acesso a humano sem condição e escopo só do negócio testados (SEC-015 a SEC-017)
- [ ] ADR de stack e de hospedagem (n8n no droplet, ou serviço próprio em App Platform ou Container Apps), ou registro de que o padrão MP foi seguido
- [ ] Pendências e hipóteses com responsável
- [ ] Suíte de segurança com os casos obrigatórios escritos
- [ ] Travas T1 a T5 instaladas, cada uma com prova de bloqueio demonstrada; `AGENTS.md`, `CLAUDE.md` e regras sem `paths:` com até 200 linhas somados
- [ ] Faixas calibradas por campo em `config/faixas.yaml`, com relatório; estabilidade medida em cinco passagens, mesmo desfecho em pelo menos 99%
- [ ] Fronteiras de verificação F1 a F10, com a F4b, com um caso na suíte de erros cada; o extrator sem campo de assunto, posição, resposta ou transferência; o apontamento do modelo só com trecho, alvo e resposta; nenhum modelo como portão de outro
- [ ] Máquina de estados desenhada no passo 0.7b: guardas por assunto em `dados-estados.md`, lista fechada, âncoras e dicionário de formas em `extrator.md`, pacote do cliente (tipos de assunto e catálogo de perguntas) em `respostas.yaml` aprovado pelo cliente; casos TUR-001 a TUR-010 e os slices do gerenciamento da conversa escritos sobre o pacote e sobre as faixas
- [ ] Núcleo do gerenciamento da conversa testado sem modelo: um assunto, vários assuntos, dúvida no meio, pedido sem atributo respondido com os destaques, resposta parcial com transferência, contexto que muda a resposta, pergunta repetida, fora do escopo com transferência no fim, lacuna de cobertura, resposta curta por tipo de expectativa, marca não conferida, versão antiga, replay do registro
- [ ] Tabela de alertas criada (lacuna de cobertura, resíduo de tradução, fonte indisponível, marca não conferida repetida) e o agente diário com a fila de revisão humana definidos
- [ ] `AGENTS.md` com a regra de commits: `git log` mostra o Matheus como autor de todo commit e como o único nome na linha `Co-Authored-By`
- [ ] Revisão da [Matriz de Segurança](https://github.com/mathpr9-code/matriz-seguranca/blob/main/matriz-de-seguranca.md) (A a J, K e as seções ativadas pela arquitetura) assinada, com data

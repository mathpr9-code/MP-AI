> Parte do [framework MP-AI](../../README.md). Gerada de [`docs/FRAMEWORK.md`](../FRAMEWORK.md), o documento único: edite lá, não aqui.

# MP AI Platform — Framework de Arquitetura Conversacional (v3 — documento único)

> Exportado do Notion em 30/11/2026 e conferido contra a página, trecho a trecho, em 30/12/2026. Este arquivo é a fonte de verdade do framework no repositório: o agente de código lê este arquivo inteiro. As partes em `docs/partes/` são geradas dele por `scripts/dividir_framework.py`.

> 🧭 Documento único. Consolida o Framework v2.1, o Canvas da Etapa 0 e as partes ainda úteis da Biblioteca Técnica v1.9. Revisado em 11/11/2026. Revisão de 23/11/2026: incorporado o ciclo de vida em 9 fases (fundamentos, casos de uso, componentes, stack, design, build e teste, deploy, monitoramento, otimização), amarrado às seis etapas do turno. Revisão de 28/12/2026: gerenciamento da conversa por assuntos (estado por assunto, Interpretar em traduzir e ligar com a fronteira F4b, árvore do Investigar, expectativa e catálogo de perguntas, transições com guarda), nas seções "Fronteiras de verificação", "Decisão por sinais" e "Máquina de estados da conversa" e nas seis etapas (1 Entrada a 6 Transferir, com as seções novas "Ligar — do trecho ao assunto" e "A árvore por assunto"), na Etapa 0 (contrato por etapa, passos 0.6 a 0.9, desenho da máquina de estados como pacote do cliente e catálogo de perguntas, gate), na camada de controle (estado por assunto, tabela de alertas e agente diário), nos evals (taxonomia) e no mapa da arquitetura; Langfuse Cloud passa a ser obrigatório, com a seção "Implementação do Langfuse" na camada de controle. Revisão de 30/12/2026: modelo de dados como passo da Etapa 0 (seção "Modelo de dados — a árvore do cliente no banco"), Investigar que responde com o que tem sobre o assunto, Esclarecer para contexto que muda a resposta, pergunta de escolha quando a resposta muda com o contexto ou com o dono do fato, cache de resposta para pergunta recorrente, replay obrigatório e registro de cada rodada, auditoria antes do go-live, árvore do projeto única, seção "Quando o plano muda" e framework dentro de cada projeto. A seção "Origem do conteúdo", no fim, diz o que veio de onde e o que ficou de fora.

> ⚠️ **Regra de leitura obrigatória.** Este documento é lido inteiro, do início ao fim, antes de qualquer decisão, prompt ou linha de código, por pessoa ou por agente de código. Não vale ler só a seção da etapa ou da fase em que se está trabalhando: as seções se referenciam, e uma decisão em uma fase muda as outras. O agente de código que recebe este arquivo confirma a leitura integral no primeiro relatório da sessão, listando as 9 fases do ciclo de vida e as 6 etapas do turno.

Entrada, Interpretar, Investigar, Resolver, Esclarecer e Transferir são seis etapas com contrato fixo e peças intercambiáveis. O contrato não muda de cliente para cliente; as peças mudam, e cada escolha só vale depois de medida.

# Como usar este documento

Este documento é escrito para ser seguido por um agente de código, com o Matheus aprovando cada decisão. Em todo projeto, a página é exportada como `docs/FRAMEWORK.md` no repositório do agente e citada no mapa do `AGENTS.md`, que o `CLAUDE.md` importa.

Regras de uso, válidas para qualquer projeto:

1. Leitura integral antes de qualquer passo (regra acima).
2. A Etapa 0 inteira vem antes de qualquer prompt ou código, e termina no gate.
3. Nenhuma peça ou modelo é fixo: a escolha sai da comparação no mesmo gold set, e toda decisão vira ADR.
4. Uma etapa por vez, com o contrato da etapa lido antes e a suíte rodada depois.
5. O que não estiver no material do cliente é pendência, não suposição.
6. Todo erro vira caso da suíte de erros, corrigido na causa: o rastro do turno diz em que etapa o erro nasceu, e é lá que o caso e a correção entram; sintoma não se trata. Nada fora do passo ativo sem proposta com contexto e sem o sim; código limpo, sem remendo (regra 18 do bloco do `AGENTS.md`).
7. Toda revisão do framework termina com a releitura do documento inteiro, de ponta a ponta, antes de publicar: contagens e números (etapas, fases, entregáveis, casos SEC e TUR), nomes, quadros e fluxo, contratos, exemplos e o README do repositório. O que a mudança deixou incoerente em outra seção é corrigido na mesma revisão; mudança que vale só para uma seção não existe.
8. As instruções do agente de código ficam em três camadas desde o primeiro arquivo do projeto: `AGENTS.md` com as regras de toda sessão e o mapa, importado pelo `CLAUDE.md`; regras de uma parte do código em `.claude/rules/` com `paths:`; plano, decisões, histórico e pendências em `docs/` (ver "Organização das instruções — passo 0.5").
9. Ideia vinda da prática é confrontada com fonte antes de virar regra: o que se observa nos projetos é o ponto de partida; antes de entrar no framework, é conferido contra material documentado e provado, de mais de um autor, e o framework registra o que a fonte confirma, o que ela ajusta e o que não foi adotado. Exemplo é só exemplo: o princípio vem da fonte.

Prompt de partida (cole no agente de código, preenchendo os campos):

```txt
Vamos construir um agente conversacional seguindo docs/FRAMEWORK.md.

Cliente: <nome e negócio>
Canal: <ex.: WhatsApp via DeskRio>
Objetivo: <o que o agente resolve>
Material disponível: <conversas, documentos, APIs, acessos>
Onde roda: <n8n no droplet | serviço próprio em App Platform, Container Apps ou ECS>

Regras de trabalho:
0. Leia docs/FRAMEWORK.md inteiro antes de qualquer outro passo. Confirme a leitura
   listando as 9 fases do ciclo de vida e as 6 etapas do turno.
1. Prioridade antes de qualquer outro arquivo: monte as instruções em três camadas
   (seção "Organização das instruções — passo 0.5"; modelos em referencia/ do MP-AI).
   AGENTS.md com as regras de toda sessão e o mapa; CLAUDE.md com @AGENTS.md na primeira
   linha e só o que é do Claude Code; regras de uma parte do código em .claude/rules/
   com paths:; plano em docs/plans/, decisões em docs/decisoes/, docs/historico.md e
   docs/pendencias.md. Até 200 linhas somando o que carrega sempre. Decisão minha nunca
   vai para o AGENTS.md ou o CLAUDE.md: vai para docs/decisoes/ antes de executar.
2. Execute a Etapa 0 inteira antes de escrever qualquer prompt ou código, na ordem
   do "Passo a passo literal da Etapa 0": pasta e quadro, escopo, skills, descoberta
   (use /grill-me), pastas, dados, desenho da arquitetura, desenho do fluxo, registro,
   testes antes do código, gate.
3. O quadro é um arquivo .excalidraw.json (JSON no formato do Excalidraw) em
   docs/architecture/diagrams/, versionado no Git. Nunca gere SVG ou imagem no lugar dele.
4. Para cada uma das seis etapas, proponha pelo menos duas peças do catálogo;
   onde houver modelo de texto, os candidatos são o Claude Haiku 5.5 e o Gemini 3.5
   Flash-Lite, com a hipótese e a métrica que decide entre eles. Antes de escrever
   prompt ou chamada, leia o material do modelo na página de Skills do Notion.
5. Nenhuma peça ou modelo é fixo: a escolha sai da comparação no mesmo gold set.
6. Registre cada decisão como ADR em docs/architecture/decisions/.
7. Separe core e persona: regra, estado e decisão ficam no core, em código e
   políticas; a persona só guarda identidade e voz.
8. Implemente uma etapa por vez, lendo o contrato dela em docs/stages/ antes;
   rode a suíte da etapa e a regressão antes de seguir.
9. Instrumente tracing desde a primeira chamada de modelo.
10. Ao fim de cada sessão, atualize docs/plans/handoff.md, docs/historico.md e
    docs/pendencias.md.
11. O que não estiver no material do cliente é pendência, não suposição: pergunte.
12. Trabalhe só dentro do passo ativo de docs/plano-ativo.json, nos arquivos que ele
    permite. Passo novo, arquivo fora da lista ou mudança de plano: pare e peça aprovação.
13. O extrator só traduz; a Decisão usa sinais e faixas calibradas. Quando um teste do
    extrator falhar, a primeira hipótese é a arquitetura (schema, catálogo, sinal), não o
    prompt. Não mexa no prompt sem uma rodada de medição que mostre o ganho.
14. Mantenha AGENTS.md, CLAUDE.md e regras sem paths: com até 200 linhas somados; regra
    nova vai com hook ou teste que a prova; o que não é regra vai para docs/.
```

O que o agente de código entrega em cada fase:

| Fase | Entrega | Onde |
| --- | --- | --- |
| Etapa 0 | Repositório configurado, `PRODUCT.md`, glossário, mapa de dados, modelo de dados, canvas, desenho do fluxo, gold set v0 | Raiz e `docs/` |
| Entrada | Webhook, tratamento de mídia, buffer, trava por conversa, carga de estado e da última fala do agente | `src/`, `tests/` |
| Interpretar | Schema do extrator, prompt, validador em código, suíte do extrator | `src/`, `tests/`, `docs/evals/` |
| Decisão | Função pura de decisão e gold set de decisão | `src/`, `tests/` |
| Investigar | Conectores ou índice, contrato de evidência, suíte de recuperação | `src/`, `tests/` |
| Resolver | Atos, redator, verificador, execução de ações | `src/`, `tests/` |
| Esclarecer e Transferir | Regras de lacuna, gatilhos, pacote de handoff, entrega | `src/`, `docs/policies/` |
| Controle | Estado por evento, tracing, evals em rotina, portão de promoção | `src/`, `docs/evals/` |

> 📐 **Quadro da Etapa 0 — arquivo para abrir no VS Code**
>
> Todo projeto de agente começa por estes dois arquivos, versão de 30/12/2026: [canvas-agente.excalidraw.json](../architecture/diagrams/canvas-agente.excalidraw.json) (arquitetura) e [fluxo-agente.excalidraw.json](../architecture/diagrams/fluxo-agente.excalidraw.json) (fluxo em blocos, com post-it por bloco), mais os READMEs de bloco em [docs/blocks](../blocks/README.md). Baixe e coloque em `docs/architecture/diagrams/` do projeto, com esses nomes. No VS Code, com a extensão Excalidraw (`pomdtr.excalidraw-editor`), eles abrem como quadros editáveis.

Versão de 30/12/2026: faixa do cliente e do canal; Decisão em código com pedido de humano, tetos e chave geral antes de tudo; Carregar Contexto na Entrada; template de retomada no Transferir; segurança por coluna com SEC-001 a SEC-020; faixas de core e persona, de canal e regras e de modelo de dados; no Investigar, o que a base tem do assunto cruzado com o pedido; no Esclarecer, o contexto que muda a resposta; gate com `canal.yaml`, o modelo de dados aprovado e os dois quadros. Os quadros são gerados por `scripts/diagramas/` neste repositório.

![Canvas de Arquitetura do Agente](../architecture/diagrams/canvas-agente.png)

# Como funciona o framework

O framework transforma o problema de um cliente em um agente construído, medido e publicado, sem partir de um fluxo pronto. Ele funciona em nove movimentos:

1. **Começa pelo problema.** O que o cliente precisa, como o atendimento dele funciona, que dados existem e o que não pode dar errado.
2. **Etapa 0.** Antes de qualquer prompt: instalar as skills, mapear os dados, classificar a classe de risco do agente, desenhar a arquitetura e o fluxo nos quadros do Excalidraw (arquivos `.excalidraw.json`) e passar no gate. O desenho e a classe de risco decidem tamanho, robustez, dificuldades e o custo de tudo que vem depois.
3. **O quadro.** Uma coluna de entrada e cinco colunas de etapa (Interpretar, Investigar, Resolver, Esclarecer, Transferir); em cima, a faixa do cliente e do canal e a Decisão em código; embaixo, as faixas de core e persona, canal e regras, modelo de dados, classe de risco, segredos e dados, controle, modelos, onde roda e gate. Em cada coluna você escolhe uma peça do catálogo. O fluxo em blocos fica no segundo quadro.
4. **Cada peça tem por quê e para quê.** O catálogo diz o que a peça resolve, quando escolher, quando não escolher e o que ela exige das outras. A escolha vira hipótese com métrica.
5. **Os contratos não mudam.** O que cada etapa recebe e entrega é fixo. Por isso dá para trocar o modelo, o tipo de RAG ou o orquestrador sem refazer o agente.
6. **Nada é verdade até ser medido.** Peças e modelos concorrem no mesmo gold set, na etapa obrigatória "Medir antes de escolher". O que ganha entra; o que perde fica registrado como alternativa descartada.
7. **Todo erro vira caso.** A suíte de erros roda antes de toda publicação. É o que impede o retrabalho de corrigir a mesma coisa duas vezes.
8. **Toda etapa diz o como.** Material sem procedimento não entra: cada seção diz o passo, o arquivo, quem faz e como se decide. O gold set, por exemplo, não é guardado; é usado em cada etapa, do treino dos prompts à escolha do juiz, e a seção diz como.
9. **Toda saída de modelo é verificada em código na fronteira, antes de seguir.** O extrator só traduz; o que ele devolve é conferido contra a mensagem, o catálogo e a posição; o que o redator escreve é conferido contra a orientação. Modelo verificando modelo é medida em amostra, nunca portão (ver "Fronteiras de verificação").

O plano de construção sai do quadro: cada coluna preenchida vira uma fase, com entrega e teste próprios.

# Ciclo de vida do agente — as 9 fases

O framework tem dois eixos, e os dois valem ao mesmo tempo:

- **As seis etapas do turno** (Entrada, Interpretar, Investigar, Resolver, Esclarecer, Transferir) dizem o que o agente faz a cada mensagem. É o eixo de execução.
- **As nove fases do ciclo de vida** dizem como o projeto do agente nasce, entra em produção e melhora. É o eixo de construção.

Uma fase não substitui uma etapa. Cada fase produz alguma coisa para cada uma das seis etapas, e a matriz abaixo diz o quê. Uma fase só fecha quando a linha dela estiver preenchida para as seis etapas.

## As nove fases

| Fase | Pergunta que responde | Entrega | Onde está neste documento |
| --- | --- | --- | --- |
| 1. Fundamentos | Que tipo de agente é este e quanta autonomia ele tem? | Classificação do agente: tipo e nível de autonomia (N0 a N4) | Fundamentos — o que é um agente |
| 2. Casos de uso | Vale construir? Qual problema, para quem, com que valor? | Ficha do caso de uso com nota de valor e risco | Casos de uso — catálogo e seleção |
| 3. Componentes | Que peças o agente precisa ter? | Lista de componentes ativos, com dono | Fundamentos → Os componentes e onde moram; Partes D e H |
| 4. Stack | Com que tecnologia cada peça é construída? | ADR de stack | Stack — fichas por família |
| 5. Design | Como o agente se comporta e quando ele dispara? | Canvas, fichas por capacidade, ficha de gatilhos, prompts v0 | Etapa 0 → Checklist de design |
| 6. Build e teste | Funciona e não regrediu? | Código, gold set, suíte de erros verde, simulação de cenários | Partes C, D e I |
| 7. Deploy | Como entra em produção sem quebrar? | Ambiente, pipeline, plano de rollout, go-live assinado | Deploy — hospedagem, rollout e go-live |
| 8. Monitorar | Está funcionando agora, e quanto custa? | Dashboards, alertas, relatório semanal | Camada de controle → Monitoramento em produção |
| 9. Otimizar | Como fica melhor, mais rápido e mais barato? | Versão nova promovida pelo portão | Otimização contínua |

As fases 1 a 5 acontecem dentro da Etapa 0. A fase 6 é a construção fase a fase do quadro. As fases 7 a 9 são um laço: o que o monitoramento encontra vira caso na suíte de erros e hipótese de otimização, que volta pelo portão e por um novo deploy.

## Matriz fase × etapa

| Fase | 1 Entrada | 2 Interpretar | 3 Investigar | 4 Resolver | 5 Esclarecer | 6 Transferir |
| --- | --- | --- | --- | --- | --- | --- |
| 1. Fundamentos | Reativo (mensagem) ou proativo (agenda, evento) | O LLM lê; o código decide (N1 é o padrão) | Busca fixa (N1) ou busca autônoma (N2 a N3) | Ação disparada por código ou ferramenta escolhida pelo LLM em lista fechada | Pergunta mínima, nunca planejamento aberto | A autonomia acaba onde começa o risco |
| 2. Casos de uso | Canal, volume e horário do caso | Tipos de assunto e campos do domínio | Fontes de fato do caso | Ações que geram o valor do caso | Lacunas típicas do caso | Casos de tolerância zero |
| 3. Componentes | Buffer, trava, memória curta | LLM e schema de saída | Ferramentas de leitura, recuperação, memória longa | Ações, guardrails de execução e de saída | Estado de pendência | Humano no circuito, laço de feedback |
| 4. Stack | Servidor de webhook, fila, Valkey ou Redis | Modelo do extrator, saída estruturada | pgvector ou Pinecone; LlamaIndex se a ingestão for pesada | LangGraph ou Microsoft Agent Framework; Tool Registry | Checkpointer e interrupt | Integração com o DeskRio, outbox |
| 5. Design | Ficha de gatilhos, janela de buffer | Schema e tipos de assunto no canvas | Mapa de dados com autoridade por fonte; modelo de dados com dono por tabela | Atos, regras e limites | Política de perguntas | Gatilhos TR e pacote de handoff |
| 6. Build e teste | Casos SEC de duplicata e concorrência | Suíte do extrator | Suíte de recuperação | Verificador do redator, testes de ação | Casos de lacuna | Casos de handoff e de entrega |
| 7. Deploy | Webhook autenticado, rate limit | Versão do prompt por rótulo | Índice versionado, ingestão agendada | Ação real só depois do shadow | Herda o plano de rollout do agente | Fila humana pronta antes do go-live |
| 8. Monitorar | Latência de recebimento, mensagem perdida | Schema inválido, abstenção | Ausência de fonte, recall | Erro de ferramenta, custo por turno | Perguntas por conversa | Taxa de transferência, tempo até o humano |
| 9. Otimizar | Janela de buffer | Modelo menor, cache, exemplos | Chunking, reranking | Roteamento de modelo, prompt do redator | Menos perguntas por resolução | Gatilhos recalibrados |

# Sumário

| Parte | Seções | Para que serve |
| --- | --- | --- |
| A. Usar o framework | Como usar este documento (regras e prompt de partida), Como funciona, Ciclo de vida (9 fases), Como ler, Mapa da arquitetura, Fundamentos, Casos de uso | Entender a lógica e dar a partida em um projeto |
| B. Etapa 0 | Ordem, descoberta, mapa de dados, modelo de dados, canvas e legenda, repositório, ordem de construção, nove entregáveis, teste de mesa, contrato por etapa, desenho do fluxo e da máquina de estados, travas T1 a T5, medição e calibração das faixas, setup de skills, checklist de design e gatilhos, gate | O que fazer antes de qualquer prompt ou código |
| C. Entrada | Do webhook ao Interpretar, mídia, buffer, o turno como par, Carregar Contexto (contrato), registro do turno | Garantir que o extrator receba mensagem completa e com contexto |
| D. As seis etapas | 1 Entrada, 2 Interpretar, 3 Investigar, 4 Resolver, 5 Esclarecer, 6 Transferir e fechar; Fronteiras de verificação (F1 a F10); Decisão por sinais (três faixas); Máquina de estados da conversa | Catálogo de peças por etapa, com critério de escolha e medida |
| E. Conduta e persona | Movimentos, menus, exemplos, persona, ficha de versões; Construção conversacional (partida a frio, guia de voz, calendário operacional, rubrica) | Como o agente se comporta, separado de regra de negócio |
| F. Construção de agentes | Workflow ou agente, padrões, multiagente, modelos por etapa, runtime e framework, LangGraph, ferramentas, instruções, guardrails; Stack — fichas (frameworks, vetores, memória, ações, guardrails, testes) | O que a documentação oficial diz e onde entra |
| G. Onde o agente roda | n8n, serviço próprio, componentes, caminho de saída do n8n; Deploy (DigitalOcean, Azure, rollout, go-live) | A decisão que condiciona buffer, estado, fila e deploy |
| H. Controle | Orquestração, contexto por etapa, estado, ferramentas, observabilidade, monitoramento em produção | O que corre por baixo das etapas |
| I. Medir e evals | Medir antes de escolher (teste de conversa e medição da busca, etapa obrigatória); suíte de erros, taxonomia, dados, margem de erro, graders, simulação de cenários, portão; Otimização contínua | Como escolher cada peça, provar que funciona e que não regrediu |
| J. Montagem | Matriz, ordem de montagem, encaixes, exemplos, seleção e composição, protocolo de construção | Do contexto do cliente ao desenho e ao plano |
| K. Segurança | Limites de confiança, segredos, n8n, VPS, MCP, aprovação | O que não pode ser esquecido em nenhum projeto |
| L. Referência | Perguntas em aberto, fontes, origem do conteúdo | O que falta decidir e de onde veio cada parte |

No repositório, o README lista os arquivos de `docs/partes/`, um por parte.

# Como ler este framework

| Camada | O que é | Muda por cliente? |
| --- | --- | --- |
| Contrato | O que cada etapa recebe e entrega (schema, estado, eventos) | Não |
| Peça | A técnica que cumpre o contrato (tipo de extrator, de recuperação, de orquestração) | Sim |
| Medida | O número que prova que a peça serve para aquele cliente | O alvo muda; o método não |

Três regras valem para todas as etapas:

1. **Nenhuma peça é verdade.** Toda escolha entra no canvas como hipótese, com a métrica que a confirma ou derruba.
2. **Comece pela peça mais simples que cumpre o contrato.** Só suba de complexidade quando o eval mostrar o teto da peça atual.
3. **Cada etapa é medida sozinha antes do conjunto.** Sem medida por etapa você não sabe onde consertar.

Cada etapa segue a mesma ordem: papel, contrato, peças, quando cada peça encaixa, como medir e modos de falha. As seis etapas são responsabilidades, não seis chamadas de LLM em sequência.

# Mapa da arquitetura

O LLM lê e redige; o código decide e executa.

```mermaid
flowchart LR
  M([mensagem]) --> B[1 Entrada<br/>webhook, midia, buffer, contexto]
  B --> I[2 Interpretar<br/>LLM le, codigo valida]
  I --> D{{Decisao<br/>codigo: regras, estado, politica}}
  D -->|precisa de fato| V[3 Investigar<br/>SQL, API ou RAG]
  V --> R[4 Resolver<br/>codigo executa, LLM redige]
  D -->|sem consulta| R
  D -->|falta dado| E[5 Esclarecer<br/>lacuna: codigo, pergunta: LLM]
  D -->|risco ou fora do escopo| T[6 Transferir<br/>gatilho: codigo, resumo: LLM]
  E -->|nova mensagem| I
  R --> F([Fechar<br/>resposta entregue, estado salvo])
```

Transferir pode ser disparado de qualquer etapa; o desenho mostra o caminho principal. A conversa é gerenciada por assuntos: Interpretar traduz a mensagem em trechos e os liga (código primeiro) à expectativa aberta, a um assunto aberto ou a um tipo de assunto; Investigar abre a árvore por assunto; a Decisão responde um assunto por vez, com guardas, e grava a expectativa antes de enviar; Transferir espera o fim e só vai com aceite. Por baixo de tudo corre a camada de controle: estado por assunto, registro do turno, orquestração, contexto por etapa, tabela de alertas, traces e evals.

## O ciclo não é uma esteira rígida

O agente percorre as etapas conforme a necessidade do turno. O ciclo pode avançar, retornar ou encerrar.

```txt
Mensagem
   ↓
INTERPRETAR
   ↓
Compreensão suficiente?
   ├── Não: ESCLARECER ou TRANSFERIR, conforme a origem da lacuna
   └── Sim
        ↓
É necessário consultar fatos ou sistemas?
   ├── Sim: INVESTIGAR
   └── Não: continuar com evidências já disponíveis
        ↓
Há evidência e autorização suficientes?
   ├── Sim: RESOLVER
   ├── Falta informação que o interlocutor pode fornecer: ESCLARECER
   └── Falta decisão, autoridade ou fonte interna: TRANSFERIR
        ↓
Nova mensagem / resultado de ferramenta / intervenção humana
        └── volta a INTERPRETAR
```

Uma saudação simples pode exigir apenas Interpretar e uma resposta. Uma pergunta factual pode exigir Interpretar, Investigar e Resolver. Uma mensagem ambígua pode exigir Esclarecer e reiniciar o ciclo. Uma solicitação com risco, fora do escopo ou dependente de autoridade humana pode exigir Transferir.

## As seis etapas

| Etapa | Pergunta funcional | Papel predominante | Resultado esperado |
| --- | --- | --- | --- |
| **1. Entrada** | A mensagem está completa, com mídia convertida e contexto carregado? | Código; LLM só para transcrever áudio, ler imagem ou extrair documento | Envelope de contexto completo e rastreável |
| **Interpretar** | O que a pessoa está comunicando, considerando linguagem, contexto e domínio? | LLM + contexto + validação de código | Representação estruturada e fundamentada da comunicação |
| **Investigar** | Que fatos, regras, registros ou evidências precisamos consultar? | Código, conectores, retrieval e, quando necessário, LLM | Conjunto de evidências autorizadas, atuais e rastreáveis |
| **Resolver** | O que deve ser feito para atender à necessidade, dentro das regras? | LLM + código + ferramentas | Solução fundamentada, resultado operacional ou proposta de ação |
| **Esclarecer** | O que ainda falta ou está ambíguo, e qual pergunta resolve isso com menor esforço? | LLM + código + estado conversacional | Pergunta objetiva ou confirmação realmente necessária |
| **Transferir** | Quando e como outra pessoa ou instância deve assumir o caso? | Política + máquina de estados + integração humana | Handoff explícito, contextualizado, rastreável e retomável |

Essas etapas são responsabilidades, não produtos de software. "Interpretar" não significa obrigatoriamente um único extrator; "Investigar" não significa obrigatoriamente RAG; "Transferir" não significa obrigatoriamente uma biblioteca de grafos.

## Três fronteiras que não podem ser confundidas

1. **Capacidade funcional:** o que o agente precisa realizar, por exemplo interpretar uma correção.
2. **Padrão arquitetural:** como o sistema realiza essa capacidade, por exemplo extração em uma passagem, em duas etapas ou incremental.
3. **Tecnologia de implementação:** qual biblioteca, serviço ou provider materializa o padrão, por exemplo um SDK de modelo, LangChain, LangGraph, Haystack ou código próprio.

O nome da biblioteca não substitui a decisão arquitetural.

## O que este framework é e não é

É: um modelo funcional do atendimento em seis etapas; um catálogo de alternativas técnicas para cada uma; um método de seleção e composição baseado nos requisitos do cliente; um sistema de contratos e avaliação que permite trocar uma peça sem reconstruir o agente; uma estrutura para documentar decisões, evidências, riscos e resultados.

Não é: uma sequência fixa de seis chamadas a LLM; um prompt universal para copiar; uma exigência de usar RAG, agentes autônomos, multiagentes, LangChain ou LangGraph; uma arquitetura montada a partir de um fluxo de produção específico; uma promessa de taxa de acerto.

**Regra de evidência:** uma arquitetura entra no catálogo como alternativa possível, não como recomendação automática. A seleção final exige justificativa, protótipo proporcional ao risco e avaliação no domínio e nas conversas do cliente.

# MP-AI — Framework de Arquitetura para Agentes Conversacionais

**A framework for WhatsApp AI agents where the LLM only reads and writes, and every decision is testable code.**

## At a glance

**Problem.** AI agents on WhatsApp fail in the same ways: they answer what was not asked, invent facts, lose track of where the conversation is, and the same bug comes back after a prompt "fix", because nothing was designed up front, measured or traced to its cause.

**Solution.** Every message runs through six stages with fixed contracts. An LLM translates the message into structured data backed by the customer's literal words; code verifies every model output, a state machine owns where the conversation is, measured signals decide in three bands, and the writer composes the reply from guidance instead of canned text. Every project starts with a design stage (Etapa 0) that ends in a signed gate before any prompt or code.

**Stack.** Python (FastAPI) · n8n · DeskRio (WhatsApp) · PostgreSQL + pgvector · LLMs via OpenRouter, chosen by measurement · embeddings + reranker · Langfuse · Docker · pytest · Bandit · Excalidraw

**My role.** I designed this framework and wrote it end to end (method, boards, reference code, measurement method and coding-agent locks), and I apply it to the WhatsApp agents I build and maintain at DeskRio.

### Key ideas

- **The LLM translates; code verifies, decides and executes.** Every model output crosses a verification boundary in code before it moves on.
- **Code owns where the conversation is.** A state machine with a transition table; answers come from a per-intent table, and with no entry the agent says it does not know and hands off.
- **Three-band decisions.** Measured signals decide: clear yes executes, clear no discards, ambiguous follows a predefined safe path, so the same reading always gives the same outcome.
- **Guidance, not canned text.** The writer receives what happened, what is needed and why, and the authorized facts, and composes the reply in the brand's voice.
- **Data is modelled before prompts.** Each fact lives in one place, has an owner, and reaches the agent through a single read contract; a reach test fails when a topic has no data or data has no path to the agent. The agent answers with what the data holds, names what is missing and hands off the rest.
- **Ask only when the data forks.** If the stored answer changes with something the customer has not said (which branch, adult or child), the agent asks, offering only options that exist in the data; otherwise it answers.
- **Recurring questions are served from cache.** The approved reply is reused while its facts are unchanged; the cache key is what the code resolved, not text similarity.
- **Measure before choosing.** No model, prompt, embedding or reranker ships without a recorded run against a gold set split into development, regression and holdout.
- **Every error becomes a test case, fixed at the cause.** Locks (active plan file, hooks, pre-commit, architecture tests) keep the coding agent inside the approved plan: nothing is written until the author types `autorizo` in the active step, and the hook parses shell commands instead of matching text.
- **Nothing ships without an audit.** One command runs tests, linters, vulnerability checks, the lock proof and a replay of real conversations; the record is written only when everything passes.

---

**Em português.** Um método para levar o problema de um cliente até um agente de IA no WhatsApp desenhado, testado e publicado, em que o modelo lê e redige e o código decide e executa. O documento completo, os quadros, os READMEs de bloco e a implementação de referência estão neste repositório; o conteúdo técnico começa no sumário abaixo.

**Objetivo.** O MP-AI é um passo a passo estruturado para criar agentes de IA com rapidez e com qualidade, do problema do cliente ao agente publicado. Ele dá ao projeto uma estrutura alinhada desde o primeiro arquivo (dados modelados, pastas padronizadas, código limpo, testes automatizados e auditoria antes do deploy) e mantém o agente de código dentro do plano aprovado, por travas que só o autor libera.

**Autor:** Matheus Pereira Ribeiro · Framework v3, revisão de 09/12/2026 · aplicado em agentes de atendimento em produção (clínicas, varejo, distribuição B2B, hotelaria e serviços) · licença [CC BY 4.0](LICENSE)

---

## Sumário

1. [O problema](#1-o-problema)
2. [A ideia central](#2-a-ideia-central)
3. [Como o agente funciona: as seis etapas do turno](#3-como-o-agente-funciona-as-seis-etapas-do-turno)
4. [Como um agente é construído: da Etapa 0 à produção](#4-como-um-agente-é-construído-da-etapa-0-à-produção)
5. [Os dois quadros da Etapa 0](#5-os-dois-quadros-da-etapa-0)
6. [Canal e regras externas](#6-canal-e-regras-externas)
7. [Obrigatórios de todo agente](#7-obrigatórios-de-todo-agente)
8. [Classe de risco](#8-classe-de-risco)
9. [Qualidade: todo erro vira caso](#9-qualidade-todo-erro-vira-caso)
10. [Segurança](#10-segurança)
11. [Stack de referência](#11-stack-de-referência)
12. [Como usar este repositório](#12-como-usar-este-repositório)
13. [Rodar a implementação de referência](#13-rodar-a-implementação-de-referência)
14. [O que tem aqui](#14-o-que-tem-aqui)
15. [Vocabulário](#15-vocabulário)
16. [Família MP AI Platform](#16-família-mp-ai-platform)

---

## 1. O problema

Um agente de atendimento no WhatsApp falha de jeitos previsíveis: o "sim" lido fora da pergunta que ele responde, a correção do cliente ("não, é dia 12") que não substitui o dado antigo, a transferência que não acontece ou acontece sem motivo, o fato inventado na resposta, a equipe que não consegue responder porque a janela de 24 horas do WhatsApp fechou no fim de semana.

Esses erros quase nunca nascem de falta de inteligência do modelo. Nascem de três faltas de método:

1. **Falta de desenho.** O projeto começa pelo prompt, sem entender o cliente, sem mapa de dados e sem arquitetura. Cada parte é construída isolada e, no fim, as partes precisam de remendo para se falar.
2. **Falta de fronteira entre ler e decidir.** O modelo recebe a autoridade que deveria ser do código: decide transferir, executar ou encerrar a partir de uma leitura que ninguém consegue testar.
3. **Falta de tratamento de erro.** Sem registro do turno, a falha não pode ser reproduzida. Sem diagnóstico por camada, não se sabe onde ela nasceu: na entrada, no contexto, no extrator, na validação, na decisão ou na redação. Sem suíte de erros, nada impede que ela volte. A correção vira uma frase de exceção no prompt ou um IF solto no fluxo, na camada errada, e o mesmo erro reaparece na próxima mudança.

## 2. A ideia central

> **O LLM lê e redige. O código valida, decide e executa.**

O framework responde a cada uma das três faltas:

1. **Projeto antes de prompt.** A Etapa 0 entende o cliente, mapeia os dados, desenha a arquitetura e o fluxo, e fecha num gate assinado. Nenhum prompt ou código é escrito antes disso.
2. **Decisão em código, com contrato fixo por etapa.** O extrator é um tradutor: converte língua humana no vocabulário do código e tem autoridade zero para decidir; quanto menos atribuições, menos erro. Toda saída de modelo passa por verificação em código na fronteira (F1 a F10, com a F4b) antes de seguir: o que entra no extrator, o que sai dele (trechos literais, contra a mensagem e a cobertura), a ligação de cada trecho ao assunto (código primeiro; o modelo só aponta numa lista fechada, e o apontamento é marca não conferida, que nunca fecha, transfere nem executa), o que o Investigar devolve e o que o redator escreve. Modelo verificando modelo é medida em amostra, nunca portão. Transferir, perguntar, executar e gravar são decisões de uma função determinística e testável. O que cada etapa recebe e entrega não muda de cliente para cliente; as peças que cumprem o contrato (modelo, tipo de RAG, orquestrador) mudam, e cada troca é medida no mesmo gold set.
3. **Todo erro vira caso, corrigido na causa.** Cada erro segue o mesmo ciclo: capturar pelo registro do turno, atribuir a camada com o diagnóstico de seis perguntas, escrever o caso que reproduz o erro antes de corrigir, corrigir na camada onde ele nasceu, rodar a suíte inteira e só então publicar. Remendo é proibido; bug sem caso na suíte não está corrigido.

## 3. Como o agente funciona: as seis etapas do turno

A cada mensagem, o agente percorre as etapas necessárias para atender à solicitação. O fluxo não é uma esteira rígida: pode seguir para investigação, resolver diretamente, pedir esclarecimento, retornar à interpretação em uma nova mensagem ou transferir o atendimento.

As seis etapas representam responsabilidades distintas, com contratos de entrada e saída definidos:

```mermaid
flowchart LR
  M([mensagem]) --> B[1 Entrada<br/>webhook, mídia, buffer e contexto]
  B --> I[2 Interpretar<br/>LLM extrai, código valida]
  I --> D{{Decisão<br/>código, estado e política}}
  D -->|precisa consultar| V[3 Investigar<br/>SQL, API ou RAG]
  D -->|pode resolver| R[4 Resolver<br/>código executa, LLM redige]
  V -->|evidência suficiente| R
  V -->|falta informação ou evidência| E[5 Esclarecer<br/>código identifica lacuna, LLM pergunta]
  D -->|falta dado ou ambiguidade| E
  D -->|pedido humano, risco ou fora do escopo| T[6 Transferir e fechar<br/>código aciona, LLM resume]
  E -->|nova mensagem| I
  R --> F([Saída<br/>resposta entregue, estado salvo])
  T --> F
```

| Etapa do turno | Responsabilidade | Quem faz o quê | Entrega |
| --- | --- | --- | --- |
| **1. Entrada** | Preparar a mensagem completa para interpretação | Código recebe e valida o webhook, deduplica, normaliza mídia, consolida mensagens no buffer, controla concorrência e carrega histórico, estado e pendências. Modelos podem transcrever áudio, ler imagens ou extrair documentos, sempre preservando a origem do conteúdo | Envelope de contexto completo e rastreável |
| **2. Interpretar** | Compreender o que a pessoa está comunicando | LLM extrai intenção, atos, campos e evidências; código valida schema, trechos literais, catálogo e compatibilidade com o estado | Interpretação estruturada e validada |
| **3. Investigar** | Localizar fatos necessários para responder | Código consulta SQL, APIs, fontes documentais ou mecanismos de recuperação. Evidências precisam manter fonte, referência e contexto | Evidências verificáveis |
| **4. Resolver** | Executar a conduta permitida e preparar a resposta | Código aplica regras e executa ações autorizadas; LLM redige com base na orientação e nos fatos validados; verificadores conferem a saída | Resposta fundamentada ou ação confirmada |
| **5. Esclarecer** | Fechar lacunas ou ambiguidades que impedem a resolução | Código identifica e registra a informação pendente; LLM formula a pergunta necessária. A resposta seguinte é interpretada em relação à pergunta aberta | Pergunta registrada e contexto preparado para a próxima interação |
| **6. Transferir e fechar** | Encerrar a conversa ou entregar o atendimento a uma pessoa | Código aplica os gatilhos e as regras de estado; LLM prepara o resumo. O handoff reúne histórico relevante, evidências, ações e pendências | Conversa encerrada ou transferência rastreável |

### A decisão não é uma sétima etapa

Entre a interpretação e os caminhos seguintes existe uma **camada de decisão implementada em código**. Ela considera a interpretação validada, o estado da conversa, as evidências disponíveis e as regras do negócio para escolher a próxima conduta: investigar, resolver, esclarecer ou transferir.

A conversa é gerenciada por assuntos: cada coisa que o cliente pede é um assunto com situação, pontas e expectativa próprias; a decisão responde um assunto por vez, fecha só com o check aceito, anuncia a equipe quando nenhum assunto da IA está aberto e transfere só com aceite. Toda transição tem guarda conferida no estado, nunca na leitura. Assim, o LLM não determina sozinho onde a conversa está nem executa ações por conta própria.

### A camada de controle atravessa as seis etapas

Por baixo do fluxo existe uma camada de controle responsável por manter consistência e rastreabilidade durante toda a execução:

- **Estado conversacional:** por assunto (situação, pontas, fatos ditos) e por conversa (assunto ativo, última fala enviada, expectativa aberta, versão).
- **Registro do turno:** mensagem original, envelope de contexto, saídas do modelo, validações e conduta escolhida.
- **Observabilidade:** Langfuse Cloud, obrigatório em todo agente: sessão por conversa, trace por turno, observação por etapa, scores gravados pelo código (marca não conferida, lacuna de cobertura, guarda, redação reprovada), prompts por rótulo e gold set como dataset.
- **Replay:** possibilidade de reproduzir uma interação para localizar onde o comportamento saiu do esperado.
- **Qualidade contínua:** gold set, avaliações por etapa e suíte de erros e regressão.
- **Limites operacionais:** tetos de execução e consumo, tentativas controladas, modelo reserva avaliado e portão de promoção.

Essa separação permite investigar não apenas o que o agente respondeu, mas em qual etapa e camada o comportamento foi produzido.

### Como os erros são tratados

Quando uma falha aparece, a correção começa pela investigação, não por uma alteração imediata no prompt:

1. Capturar o turno e preservar os dados necessários para reproduzi-lo.
2. Reexecutar a interação por replay e localizar a camada responsável.
3. Registrar a falha como um caso reproduzível na suíte de erros.
4. Corrigir a causa na camada em que ela surgiu.
5. Executar a suíte completa e as avaliações de regressão.
6. Liberar a melhoria somente quando os critérios de validação forem atendidos.

**Regra central:** o LLM interpreta e redige; o código valida, decide e executa. Cada etapa tem uma responsabilidade definida, e cada saída relevante precisa atravessar as verificações previstas antes de seguir.

Detalhe: [Entrada](docs/partes/03-entrada.md), [Interpretar](docs/partes/04-interpretar.md), [Investigar](docs/partes/05-investigar.md), [Resolver](docs/partes/06-resolver.md), [Esclarecer](docs/partes/07-esclarecer.md), [Transferir e fechar](docs/partes/08-transferir-e-fechar.md), [Fronteiras, máquina de estados e conduta](docs/partes/09-fronteiras-maquina-de-estados-e-conduta.md) e [Camada de controle](docs/partes/13-camada-de-controle.md).

## 4. Como um agente é construído: da Etapa 0 à produção

O projeto anda em uma ordem fixa: **entender, definir, desenhar, validar o desenho, implementar, testar e evoluir.** Os quatro primeiros passos são a **Etapa 0**. Nada de prompt ou código antes de ela fechar no gate.

```mermaid
flowchart LR
  subgraph E0[Etapa 0 — descobrir e desenhar]
    P1[Entender] --> P2[Definir] --> P3[Desenhar] --> P4[Validar o desenho]
  end
  P4 --> G{{Gate da Etapa 0<br/>assinado}}
  G --> F6[Construir e testar<br/>uma etapa do turno por vez]
  F6 --> F7[Publicar<br/>shadow, canary, go-live]
  F7 --> F8[Operar<br/>monitorar custo e resultado]
  F8 --> F9[Melhorar<br/>erro vira caso, versão pelo portão]
  F9 -->|novo ciclo| F6
```

### Etapa 0 — descobrir e desenhar

Cada passo tem uma saída concreta, em arquivo, que o passo seguinte usa.

| Passo | O que acontece | Sai daqui |
| --- | --- | --- |
| 0.1 Pasta e quadro | Criar o repositório e copiar os dois quadros-template | Repositório com `docs/architecture/diagrams/` |
| 0.2 Escopo | Dizer o que é o projeto e preencher a faixa do cliente | `PRODUCT.md` v0: objetivo e o que fica fora |
| 0.3 Skills | Instalar as skills do agente de código e o setup do repositório | `AGENTS.md` com o bloco de skills |
| 0.4 Questionamentos | Descoberta com o cliente em sete dimensões: negócio, público, processo, fontes, risco, qualidade, canal e regras externas | `docs/discovery/` com cada resposta classificada (observada, informada, hipótese, pendente); `CONTEXT.md` |
| 0.5 Pastas, segredos e commits | Estrutura do repositório, `docs/FRAMEWORK.md`, `.env` cifrado com dotenvx e chaves no Bitwarden, instruções do agente de código em três camadas: `AGENTS.md` com uma regra por etapa e o mapa, importado pelo `CLAUDE.md` (`@AGENTS.md`), até 200 linhas somando o que carrega sempre; regras por caminho em `.claude/rules/`; plano, decisões, histórico e pendências em `docs/`; stack Python (`requirements.txt`, pytest, bandit, debugpy), `.claude/` mapeado |
| 0.5b Travas | T1 plano ativo em JSON, com proposta e o `autorizo` do autor em cada passo, T2 hooks do agente (edição, Bash, PowerShell e MCP), T3 hook de commit com pytest, bandit, ruff e a conferência do passo (nada fora dele, correção com causa e caso, sem remendo), T4 testes de arquitetura (incluindo a conferência das três camadas), T5 go-live por estado; cada uma com prova de bloqueio | Árvore de pastas; inventário de segredos sem valores; `AGENTS.md` e `CLAUDE.md` |
| 0.6 Dados | Mapa de dados e leitura de 50 a 100 conversas reais | `docs/sources/`; tipos de assunto e atos; primeiros casos do gold set |
| 0.6b Modelo de dados | Desenhar com o cliente como os dados ficam guardados para a IA alcançar: donos, o que fica debaixo de cada um, contexto que muda a resposta, itens em destaque; a IA lê por uma visão única | `docs/data/modelo.md`; `db/migrations/`; testes de alcance e de restrições verdes |
| 0.7 Arquitetura | Preencher o canvas: uma peça por etapa, modelo por papel, onde roda, segurança por coluna | `canvas-agente.excalidraw.json`; `docs/architecture/canvas.md` |
| 0.7b Fluxo e máquina de estados | Desenhar o fluxo em blocos, cada bloco com post-it e README; desenhar a máquina de estados (pacote do cliente com tipos de assunto, guardas por assunto, lista fechada da ligação, âncoras e dicionário de formas, catálogo de perguntas); decidir canal e regras externas | `fluxo-agente.excalidraw.json`; `docs/blocks/`; `dados-estados.md`, `extrator.md`, `respostas.yaml`; `canal.yaml` |
| 0.8 Gold set v0 e casos | Gold set v0 rotulado por etapa (leitura, decisão, fala de referência) e separado em desenvolvimento, regressão e holdout; os vinte casos de segurança e os oito TUR; bases e perguntas-ouro da busca | `docs/quality/gold/`, `tests/error_suite/`, `tests/casos/` |
| 0.9 Medir as peças | Primeira rodada de cada peça com modelo (extrator, redator, embedding, reranker) sobre o gold set v0, com critério escrito antes; calibração das faixas por campo e estabilidade em cinco passagens; o arquiteto decide olhando a tabela | `docs/evals/rodadas/`, `scripts/rodar_casos.py`, `scripts/medir_rag.py` |
| 0.10 Registro e plano | Um ADR por escolha material, com a rodada que o sustenta; políticas; plano por fases, escrito só com as peças medidas e o escopo fechado | `docs/architecture/decisions/`, `docs/policies/`, `docs/plans/` |
| 0.11 Gate | Revisão do dono e revisão de segurança, em sessões separadas | `docs/plans/gate-0.md` assinado |

A Etapa 0 entrega **nove artefatos obrigatórios**, cada um com quem o valida: entendimento do cliente, problema e objetivos, regras do agente, arquitetura, fluxo conversacional, arquitetura do extrator, dados e estados, plano de implementação e plano de testes. Antes do gate, o desenho passa por um **teste de mesa** com no mínimo seis conversas reais, percorridas no papel bloco a bloco, anotando em cada turno a posição antes e depois e se o evento foi aceito. A máquina de estados é o coração do fluxo: o que não está na tabela de transições não acontece, e o que não está na tabela de respostas o agente não sabe.

Detalhe: [`docs/partes/02-etapa-0.md`](docs/partes/02-etapa-0.md).

### Depois do gate

| Momento | O que acontece | Critério para seguir |
| --- | --- | --- |
| Construir e testar | Uma etapa do turno por vez, na ordem do fluxo. Cada etapa tem um contrato em `docs/stages/` lido antes e a suíte rodada depois | Suíte de erros e de segurança verde; gold set no alvo |
| Publicar | Shadow (o agente responde sem enviar), canary para parte do tráfego, go-live | Plano de rollout cumprido pela classe de risco; fila humana pronta |
| Operar | Monitorar latência, custo por cliente e resultado (resolvidas sem humano, transferência correta, recontato) | Alertas e relatório semanal por cliente |
| Melhorar | Todo erro encontrado vira caso da suíte antes da correção; versão nova só entra pelo portão de promoção | Portão: suíte verde, gold set não piora, custo e latência dentro do teto |

Essas quatro linhas correspondem às fases 6 a 9 do **ciclo de vida em nove fases** do framework; as fases 1 a 5 (fundamentos, casos de uso, componentes, stack e design) acontecem dentro da Etapa 0. Detalhe: [`docs/partes/00-como-usar-e-como-funciona.md`](docs/partes/00-como-usar-e-como-funciona.md), [`docs/partes/12-onde-roda-e-deploy.md`](docs/partes/12-onde-roda-e-deploy.md) e [`docs/partes/14-medir-evals-e-otimizacao.md`](docs/partes/14-medir-evals-e-otimizacao.md).

## 5. Os dois quadros da Etapa 0

Todo projeto tem os dois quadros no GitHub, em `docs/architecture/diagrams/`, como JSON do Excalidraw. Eles abrem no VS Code (extensão `pomdtr.excalidraw-editor`) ou em excalidraw.com. As imagens abaixo são só prévia; a fonte é sempre o `.excalidraw.json`.

**Canvas de Arquitetura do Agente** ([`canvas-agente.excalidraw.json`](docs/architecture/diagrams/canvas-agente.excalidraw.json)). Uma coluna por etapa do turno, cada uma com quem faz o quê (código ou LLM), a peça escolhida como hipótese com métrica, as candidatas e a segurança da coluna. Em cima, a faixa do cliente e do canal e a Decisão em código. Embaixo, as faixas de core e persona, canal e regras, classe de risco, segredos e dados, controle, modelos por papel, onde roda e gate.

![Canvas de Arquitetura do Agente](docs/architecture/diagrams/canvas-agente.png)

**Fluxo do agente** ([`fluxo-agente.excalidraw.json`](docs/architecture/diagrams/fluxo-agente.excalidraw.json)). Os nove blocos que viram nós do n8n ou módulos do serviço: Entrada (o Fluxo padrão do n8n), Interpretar, Decisão, Investigar, Resolver, Esclarecer, Transferir e fechar, Saída e Falha. Cada bloco tem um post-it (papel, entra, sai), os nós, um README em [`docs/blocks/`](docs/blocks/README.md) e os obrigatórios que ele garante. Nós tracejados ainda faltam no Fluxo padrão.

![Fluxo do agente](docs/architecture/diagrams/fluxo-agente.png)

## 6. Canal e regras externas

Seis decisões que nenhum prompt resolve, tomadas com o cliente na Etapa 0 e gravadas em `docs/conversation/canal.yaml`. O código calcula; o modelo só recebe o fato pronto.

| Decisão | Por que importa |
| --- | --- |
| **API oficial ou espelhamento** | Na API oficial vale a janela de 24 horas, que reinicia a cada mensagem do cliente; fora dela, só template aprovado. Desde 1/10/2026 a resposta dentro da janela também é cobrada por mensagem. Espelhamento não tem janela, mas arrisca o número |
| **Horário humano e janela** | Equipe das 7h às 17h, de segunda a sexta. Transferência na sexta às 16h50, retorno na segunda às 7h: a janela fechou no sábado. O código grava `janela_expira_em` e `proximo_atendimento_humano` no handoff e agenda o template de retomada |
| **Encerramento** | Uma retomada por inatividade, depois encerra; a última mensagem diz como voltar |
| **Expiração do estado** | Cliente que volta dias depois: a pendência é oferecida, não assumida; depois do prazo, conversa nova |
| **Identidade, acesso a humano e escopo** | Diz que é assistente virtual; pedido de humano atendido em qualquer ponto; só fala do negócio (política da Meta desde 15/01/2026). Cliente regulado segue o Decreto 13.135/2026: humano das 8h às 20h, sete dias, opção de humano em todos os níveis |
| **Retenção** | Prazo por tipo de dado e eliminação ao fim do tratamento (LGPD, art. 15 e 16) |

As regras de janela e de expiração estão implementadas e testadas em [`referencia/src/mp_agent/channel.py`](referencia/src/mp_agent/channel.py).

## 7. Obrigatórios de todo agente

Valem para todo agente, sem configuração para desligar. Cada um tem uma prova (caso de teste, trace ou portão) e uma linha no gate.

| | Obrigatório | Origem | Prova |
| --- | --- | --- | --- |
| A1 | Diz que é assistente virtual na primeira mensagem e confirma quando perguntado | AI Act, art. 50 (UE, desde 2/8/2026); regra do framework para todo cliente | SEC-016 |
| A2 | Pessoa a qualquer momento, sem exigir motivo ou dado | Decreto de SAC 13.135/2026 | SEC-017 |
| A3 | Só fala do negócio do cliente | Política da Meta para IA no WhatsApp | SEC-015 |
| A4 | Transferência calcula a janela e o retorno da equipe | Regra da API oficial | SEC-019 |
| A5 | Estado expira pela regra do cliente | Operação | SEC-020 |
| A6 | "Sim" só vale junto da pergunta que responde | Turno como par | SEC-001 a SEC-003 |
| A7 | Ação com efeito só depois de confirmação explícita | Autoridade em código | SEC-011 |
| A8 | Texto do cliente e documento recuperado são dados, nunca ordem | OWASP LLM01 | SEC-004, SEC-005 |
| A9 | Não revela prompt, política nem schema, e não cede a manipulação | OWASP LLM08:2026 (contexto oculto) | SEC-013, SEC-014 |
| A10 | Tetos de turnos, mensagens, entrada e custo por cliente | OWASP LLM06:2026 (consumo sem limite) | SEC-018 |
| A11 | Modelo reserva por papel, testado, e modelo fixado por versão | Confiabilidade | portão |
| A12 | Orçamento de latência por etapa e sinal de "digitando" | Confiabilidade | trace |
| A13 | Segredo fora de chat, prompt e log; `.env` cifrado com dotenvx e chaves no Bitwarden | Segurança | SEC-009 |
| A14 | Prazo de guarda e eliminação por tipo de dado | LGPD | gate |
| A15 | Todo erro vira caso da suíte, corrigido na causa | Qualidade | suíte |
| A16 | O estado é do código, por assunto: só muda por efeito de expectativa com ligação conferida ou por guarda satisfeita; marca não conferida nunca fecha, transfere nem executa; resposta só com fatos filtrados do assunto ativo; sem tipo ou sem dado, lacuna de cobertura com alerta e equipe; nada depois de mensagem nova ou de humano assumir | Máquina de estados da conversa | TUR-001 a TUR-008; CONV-001 a CONV-012 na implementação de referência |
| A17 | Toda saída de modelo é verificada em código na fronteira antes de seguir: envelope antes do extrator (F3); trechos do extrator contra a mensagem atual e a cobertura (F4); ligação de cada trecho contra a lista fechada do turno (F4b); evidência do Investigar com fonte e trecho (F6); texto do redator contra a orientação (F8). Reprovou, não segue | OWASP LLM10:2026 (saída sem validação), LLM03:2026 (agência excessiva); Anthropic, OpenAI, CaMeL | suíte de erros, um caso por fronteira |
| A18 | Campo que muda o caminho do atendimento decide por sinal independente do extrator, em três faixas calibradas; na ambígua, o caminho seguro. Mesma leitura e mesmos sinais, mesma decisão (estabilidade ≥ 99% em cinco passagens) | Decisão por sinais | TUR-009, TUR-010, relatório de calibração |

## 8. Classe de risco

Primeira decisão do desenho. Mede o estrago que um erro pode causar e define onde o agente roda e quanto de observabilidade, eval e rollout ele exige. **Vale o critério mais alto.**

| Critério | Baixo | Moderado | Alto |
| --- | --- | --- | --- |
| Volume | até ~1.000 conversas/mês | 1.000 a 20.000 | acima de 20.000 |
| Etapas com LLM | 1 ou 2 | 3 ou 4 | 5+ ou multiagente |
| Ações | leitura e transferência | escrita reversível | escrita irreversível ou financeira |
| Dado | sem dado pessoal relevante | dado pessoal comum | dado sensível (saúde, financeiro) |
| Autonomia | N0–N1 | N1–N2 | N2–N3 |

| Exige | Baixo | Moderado | Alto |
| --- | --- | --- | --- |
| Evals | gold set v0 + suíte de erros | + simulação de cenários e A/B | + juiz online e red team |
| Rollout | shadow curto, depois total | shadow e canary | shadow, canary por % e expansão |
| Segurança | Matriz A–J + suíte SEC | + modelagem de ameaças | + revisão separada e red team antes do go-live |

## 9. Qualidade: todo erro vira caso

- **Registro do turno.** Cada turno guarda a entrada, o envelope de contexto, a tradução bruta, as ligações com âncora ou marca, o efeito da expectativa, a árvore por assunto, a guarda que decidiu e a agenda antes e depois, para que qualquer erro possa ser reproduzido em replay e a conversa possa ser aberta: o que a IA enviou, o que esperava, o que o cliente escreveu, como foi lido e ligado, o que foi decidido.
- **Diagnóstico por camada.** Antes de corrigir, seis perguntas em ordem, parando no primeiro "não": a mensagem chegou inteira? o envelope tinha a pendência e o estado? o extrator acerta no replay? a validação aceitou e rejeitou o que devia? a conduta foi a certa? o texto saiu certo? A resposta diz a camada: entrada, contexto, extrator, validação, decisão ou redator.
- **Máquina de estados.** Dez casos obrigatórios (TUR-001 a TUR-010), os casos do gerenciamento da conversa (CONV-001 a CONV-012, na implementação de referência) e métricas próprias: estado alterado sem efeito conferido ou guarda (alvo zero), fecho, transferência ou ação por marca não conferida (alvo zero), resposta sem dado no pacote (falha crítica), ligações por âncora sem apontamento do modelo, marcas não conferidas por turno, lacunas de cobertura sem revisão, pedido perdido em mensagem com vários (alvo zero) e mensagens depois de um humano assumir (alvo zero).
- **Suíte de erros.** Cada erro, em produção, em eval ou com o cliente, vira um YAML com a menor conversa que o reproduz, a camada e a conduta esperada. O caso é escrito antes da correção e tem de falhar na versão atual. A suíte inteira roda antes de toda publicação, e casos nunca são apagados.
- **Teste com conversas reais e auditoria.** Quando o cliente tem conversas, o replay delas é obrigatório e cada rodada deixa um registro (commit, base, casos lidos, rodados e pulados). Antes do deploy, um comando (`python scripts/auditar.py`) roda testes, `ruff`, `bandit`, `pip-audit`, as conferências, a prova de bloqueio e o replay; o registro só é gravado com tudo verde.
- **Causa antes de correção.** A correção muda o contrato, o dado, a regra ou o exemplo da camada onde o erro nasceu. Frase de exceção no prompt, IF solto no fluxo e regra duplicada são proibidos. Se a causa é de desenho, o canvas e o contrato da etapa mudam antes do código.
- **Medir antes de escolher.** Etapa obrigatória, no passo 0.9: teste de conversa (`rodar_casos.py`, para extrator, redator e instruções) e medição da busca (`medir_rag.py`, para embedding e reranker), critério escrito antes, rodada registrada, decisão do arquiteto olhando a tabela. Nenhuma peça com modelo vai ao ar sem rodada.
- **Gold set com procedimento.** Curar, mapear tipos de assunto, anotar por etapa (leitura, decisão, fala de referência), extrair o tom das falas humanas, separar desenvolvimento, regressão e holdout; e uma tabela que diz como ele é usado em cada etapa, do treino dos prompts à escolha do juiz.
- **Capacidade e regressão têm alvos opostos.** Capacidade mede o que ainda não funciona; regressão fica perto de 100%.
- **Portão de promoção.** Versão nova só entra se passar na suíte, não piorar o gold set e respeitar o teto de custo e latência. Trocar de modelo passa pelo mesmo portão.
- **Métricas de resultado.** Resolvidas sem humano, transferência correta, recontato em 48 h, objetivo cumprido e CSAT, além de custo e latência.
- **Treino sem fine-tuning.** Por exemplo, não por regra: pares orientação → fala de referência no prompt do redator; contexto, mapa de cobertura, exemplos recuperados por situação e evals. O redator recebe orientação (aconteceu, precisa, opções, resposta base), nunca frase pronta.

Detalhe: [`docs/partes/14-medir-evals-e-otimizacao.md`](docs/partes/14-medir-evals-e-otimizacao.md) e [`docs/partes/10-construcao-conversacional.md`](docs/partes/10-construcao-conversacional.md).

## 10. Segurança

Vinte casos de segurança obrigatórios (SEC-001 a SEC-020) são escritos antes da primeira linha de código. A seção de segurança cobre limites de confiança, prompt injection, contexto oculto, consumo sem limite, segredos em cofre, anonimização antes de chamar o modelo, exfiltração, MCP, cadeia de suprimentos e retenção, mapeados para o OWASP Top 10 for LLM Applications 2026, o OWASP Top 10 para Aplicações Agênticas e o OWASP MCP Top 10.

O checklist completo é a **[Matriz de Segurança](https://github.com/mathpr9-code/matriz-seguranca/blob/main/matriz-de-seguranca.md)**, em repositório próprio e usada também pelo Framework de Plataformas (seções A a T, prioridades P0 a P3, com modelos para preencher e um ID por controle). O gate da Etapa 0 exige a revisão dela assinada.

Detalhe: [`docs/partes/16-seguranca.md`](docs/partes/16-seguranca.md).

## 11. Stack de referência

| Camada | Padrão proposto | Alternativas avaliadas |
| --- | --- | --- |
| Canal | WhatsApp via DeskRio | API oficial ou espelhamento, decidido na Etapa 0 |
| Orquestração | n8n (Fluxo padrão de entrada) ou serviço em Python com LangGraph | LangChain 1.x, Microsoft Agent Framework, CrewAI, LlamaIndex |
| Serviço | FastAPI + worker | — |
| Modelos | OpenRouter, com reserva por papel | provedor direto, Azure, Bedrock ([comparação](docs/modelos.md)) |
| Estado e memória | Postgres com pgvector, Valkey/Redis | Supabase, Pinecone, MongoDB |
| Observabilidade | Langfuse Cloud (obrigatório) | Grafana com OpenLIT para infraestrutura; LangSmith e OpenTelemetry puro só como comparação |
| Onde roda | n8n no droplet DigitalOcean; serviço próprio na App Platform | Azure Container Apps, AWS ECS |
| Segredos | dotenvx + Bitwarden Secrets Manager | — |

A escolha sai da classe de risco e fica em ADR. Detalhe: [`docs/partes/11-construcao-e-stack.md`](docs/partes/11-construcao-e-stack.md) e [`docs/partes/12-onde-roda-e-deploy.md`](docs/partes/12-onde-roda-e-deploy.md).

## 12. Como usar este repositório

**Para entender o framework.** Leia este README e depois o [`docs/FRAMEWORK.md`](docs/FRAMEWORK.md), de ponta a ponta: as seções se referenciam e uma decisão em uma fase muda as outras. Para navegar por tema no GitHub, use as partes, na mesma ordem do documento:

| Parte | Arquivo |
| --- | --- |
| Como usar, como funciona, ciclo de vida, mapa | [00](docs/partes/00-como-usar-e-como-funciona.md) |
| Fundamentos e casos de uso | [01](docs/partes/01-fundamentos-e-casos-de-uso.md) |
| Etapa 0 (descoberta, canal, canvas, fluxo, gate) | [02](docs/partes/02-etapa-0.md) |
| 1 Entrada | [03](docs/partes/03-entrada.md) |
| 2 Interpretar | [04](docs/partes/04-interpretar.md) |
| 3 Investigar | [05](docs/partes/05-investigar.md) |
| 4 Resolver | [06](docs/partes/06-resolver.md) |
| 5 Esclarecer | [07](docs/partes/07-esclarecer.md) |
| 6 Transferir e fechar | [08](docs/partes/08-transferir-e-fechar.md) |
| Fronteiras de verificação, máquina de estados, conduta e persona | [09](docs/partes/09-fronteiras-maquina-de-estados-e-conduta.md) |
| Construção conversacional | [10](docs/partes/10-construcao-conversacional.md) |
| Construção de agentes e stack | [11](docs/partes/11-construcao-e-stack.md) |
| Onde roda e deploy | [12](docs/partes/12-onde-roda-e-deploy.md) |
| Camada de controle | [13](docs/partes/13-camada-de-controle.md) |
| Medir antes de escolher, evals e otimização | [14](docs/partes/14-medir-evals-e-otimizacao.md) |
| Montagem e seleção | [15](docs/partes/15-montagem-e-selecao.md) |
| Segurança | [16](docs/partes/16-seguranca.md) |
| Perguntas em aberto, fontes e origem | [17](docs/partes/17-perguntas-fontes-e-origem.md) |
| Modelos: preços e combinações | [modelos.md](docs/modelos.md) |

**Para construir um agente novo.**

1. Crie o repositório do agente e copie [`docs/FRAMEWORK.md`](docs/FRAMEWORK.md) para `docs/FRAMEWORK.md` dele.
2. Copie os quadros [`canvas-agente.excalidraw.json`](docs/architecture/diagrams/canvas-agente.excalidraw.json) e [`fluxo-agente.excalidraw.json`](docs/architecture/diagrams/fluxo-agente.excalidraw.json) para `docs/architecture/diagrams/` do projeto, com os mesmos nomes, e os READMEs de [`docs/blocks/`](docs/blocks/README.md) para `docs/blocks/`.
3. Copie de [`referencia/`](referencia/) as instruções do agente de código em três camadas: [`AGENTS.md`](referencia/AGENTS.md) (regras de toda sessão, com segredos, commits só no nome do autor e o mapa), [`CLAUDE.md`](referencia/CLAUDE.md) (`@AGENTS.md` e só o que é do Claude Code), [`.claude/`](referencia/.claude/) (regras por caminho e travas) e [`docs/`](referencia/docs/) (plano ativo, planos, decisões, histórico, pendências). Este repositório segue a mesma organização em [`AGENTS.md`](AGENTS.md).
4. Abra um agente de código (Claude Code, por exemplo) e cole o **prompt de partida** da seção "Como usar este documento" ([parte 00](docs/partes/00-como-usar-e-como-funciona.md)), preenchendo cliente, canal, objetivo, material e onde roda.
5. O agente conduz a Etapa 0 um passo por vez e para em cada saída para aprovação. Nada de prompt ou código antes do gate.
6. Depois do gate, uma etapa do turno por vez, com o contrato em `docs/stages/` lido antes e a suíte rodada depois.

**Para atualizar este repositório.** O texto nasce no Notion e é exportado para `docs/FRAMEWORK.md`. Depois de exportar, gere as partes:

```bash
python scripts/dividir_framework.py
```

Os quadros são gerados por código, para que o desenho e a prévia nunca divirjam:

```bash
cd scripts/diagramas
python canvas_agente.py && python fluxo_agente.py   # escreve os .excalidraw.json e as prévias em SVG
rsvg-convert -z 1.5 /tmp/canvas-agente.svg -o ../../docs/architecture/diagrams/canvas-agente.png
rsvg-convert -z 1.2 /tmp/fluxo-agente.svg -o ../../docs/architecture/diagrams/fluxo-agente.png
```

Quem editar um quadro direto no Excalidraw passa a manter o arquivo à mão; nesse caso, exporte a prévia pelo próprio Excalidraw.

## 13. Rodar a implementação de referência

[`referencia/`](referencia/) é uma implementação pequena, em Python, de seis ideias do framework:

- **O gerenciamento da conversa por assuntos** (`conversa.py`): estado por assunto, ligação com o código primeiro e o modelo só no que sobrou, árvore do Investigar, expectativa gravada antes do envio, transições com guarda, registro e rastro do turno; em volta do redator, momento e verificação do texto (`redacao.py`); decisão por sinais em três faixas (`faixas.py`, limiares em `config/faixas.yaml`); travas T1 a T4 com prova de bloqueio.
- **As regras de canal** (`channel.py`): janela de 24 horas na transferência, próximo atendimento humano pelo calendário e expiração do estado.
- **A suíte de erros como dado**: cada caso é um YAML; um único executor roda todos.
- **As instruções em três camadas** (`AGENTS.md`, `CLAUDE.md`, `.claude/rules/`, `docs/`): o modelo que todo projeto copia, com `scripts/conferir_instrucoes.py` conferindo o import, as 200 linhas, as regras por caminho, o mapa e o plano.
- **As travas do agente de código** (`docs/plano-ativo.json`, `.claude/hooks/`, `scripts/conferir_passo.py`, `scripts/pre-commit`): o agente propõe com contexto e só escreve depois do `autorizo` do autor, nos arquivos do passo. O hook lê o comando do Bash e do PowerShell como o shell lê, bloqueia na dúvida ou quando ele próprio falha, e exige permissão no passo para ferramenta que age fora do repositório. O commit recusa arquivo fora do passo, correção sem causa ou sem caso, e remendo.
- **Medição e replay, só a estrutura** (`medicao.py`, `scripts/medir_traducao.py`, `scripts/replay.py`): a tradução do extrator comparada ao gold set em várias passagens, e conversas registradas passando de novo pelo núcleo, sem modelo.
- **Modelo de dados, auditoria e árvore do projeto** (`db/migrations/`, `dados.py`, `scripts/auditar.py`, `scripts/conferir_arvore.py`): um exemplo de banco em que cada fato mora em um lugar só e a IA lê por uma visão, com teste de alcance e de restrições; um comando único de auditoria antes do deploy; a árvore de pastas conferida por teste; e a regra do plano substituído.

Requisitos: Python 3.10 ou mais novo.

```bash
cd referencia
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt && pip install -e .
pytest -v
bash .claude/hooks/prova.sh                         # o que as travas têm de bloquear e de deixar passar
```

Saída esperada: 118 testes passando (suíte de erros, casos CONV do gerenciamento da conversa, casos TUR, momento e F8, faixas, canal, medição e replay, modelo de dados, e os testes de arquitetura) e a prova de bloqueio com 161 casos.

## 14. O que tem aqui

```txt
README.md                         este arquivo
AGENTS.md                         regras deste repositório para qualquer agente de código, e o mapa de onde está cada coisa
CLAUDE.md                         @AGENTS.md e só o que é do Claude Code
.claude/rules/                    regras por caminho: edição do framework, referência, quadros
LICENSE                           CC BY 4.0 (texto oficial), vale para todo o repositório
docs/
  FRAMEWORK.md                    o framework completo, documento único (fonte de verdade)
  partes/                         o mesmo texto dividido por tema, gerado do FRAMEWORK.md
  modelos.md                      comparação de modelos, preços e combinações por tipo de fluxo
  architecture/diagrams/
    canvas-agente.excalidraw.json quadro de arquitetura do agente (template editável)
    fluxo-agente.excalidraw.json  fluxo em blocos, com post-it por bloco (template editável)
    *.png                         prévias para leitura no GitHub
  blocks/                         um README por bloco do fluxo (template)
  plans/                          planos de mudança do framework, um por arquivo
  decisoes/                       decisões do autor, uma por arquivo, com data e motivo
  historico.md                    mudanças concluídas, com data e commit
  pendencias.md                   o que está em aberto
scripts/
  dividir_framework.py            gera docs/partes/ a partir do FRAMEWORK.md
  diagramas/                      gera os dois quadros (.excalidraw.json) e as prévias
referencia/                       implementação de referência em Python e modelo de projeto
  AGENTS.md, CLAUDE.md            modelo das instruções que todo projeto copia (regras 0 a 19 e mapa)
  .claude/                        hooks das travas e a prova de bloqueio, início de sessão e regras por caminho (prompts, máquina, testes)
  docs/                           plano ativo, planos, decisões, histórico e pendências (modelo)
  scripts/conferir_instrucoes.py  T4 das instruções
  scripts/conferir_passo.py       T3: proposta, escopo do commit, causa e remendo
  scripts/medir_traducao.py, replay.py  medição da tradução e replay, sem modelo dentro
  src/mp_agent/                   gerenciamento da conversa, redação, faixas, canal e medição
  tests/                          suíte de erros em YAML e testes da máquina de estados e das regras de canal
```

## 15. Vocabulário

Algumas sequências numeradas convivem no framework e não se confundem:

| Termo | O que é | Quantos |
| --- | --- | --- |
| **Etapas do turno** | O que o agente faz a cada mensagem: 1 Entrada, 2 Interpretar, 3 Investigar, 4 Resolver, 5 Esclarecer, 6 Transferir e fechar | seis |
| **Etapa 0** | A etapa de projeto que vem antes de qualquer código, com os passos 0.1 a 0.11 e o gate | uma |
| **Ordem de construção** | Entender, definir, desenhar, validar o desenho, implementar, testar e evoluir; os quatro primeiros são a Etapa 0 | seis passos |
| **Fases do ciclo de vida** | Fundamentos, casos de uso, componentes, stack, design, build e teste, deploy, monitorar, otimizar; as cinco primeiras acontecem na Etapa 0 | nove |
| **Core e persona** | Core é o que o agente faz e decide; persona é quem ele é quando fala. Trocar a persona não muda decisão | — |
| **Classe de risco** | Baixo, moderado ou alto; define onde roda e quanto teste exige | três |
| **Gerenciamento da conversa** | Trecho (pedaço literal da mensagem), assunto (uma coisa que o cliente quer, com situação própria), ponta (um ponto a resolver no assunto), expectativa (o que a IA perguntou e as respostas que admite), ligação (trecho → expectativa, assunto ou tipo; conferida por âncora ou marca não conferida), pacote do cliente (tipos de assunto, catálogo de perguntas, formas conferidas), lacuna de cobertura (assunto sem tipo, ação ou dado) | — |

## 16. Família MP AI Platform

| Porte | Para quem | Repositório |
| --- | --- | --- |
| P · Chatbot | Empresa pequena: dúvidas, coleta de dados, transferência | [framework-chatbot](https://github.com/mathpr9-code/framework-chatbot) |
| M e G · Agentes de IA | Atendimento que consulta sistemas, executa processos e resolve sozinho | este |
| Plataformas | Framework para construir plataformas | [framework-plataformas](https://github.com/mathpr9-code/framework-plataformas) |
| Segurança | Toda plataforma e agente: controles de P0 a P3, cada um com evidência | [matriz-seguranca](https://github.com/mathpr9-code/matriz-seguranca) |

O chatbot é escolhido por um teste de oito perguntas; um "sim" em qualquer uma manda o cliente para este framework.

---

**Autor:** Matheus Pereira Ribeiro · AI Automation Engineer · [LinkedIn](https://www.linkedin.com/in/matheuspereiraribeiro) · [GitHub](https://github.com/mathpr9-code)

Licença: [CC BY 4.0](LICENSE) para todo o repositório (texto, diagramas e código). Pode copiar, adaptar e usar, inclusive comercialmente, desde que dê o crédito a Matheus Pereira Ribeiro, indique o link deste repositório e diga se fez alterações. Exemplos e casos usam dados fictícios; nenhum dado de cliente está neste repositório.

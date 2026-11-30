# MP-AI — Framework de Arquitetura para Agentes Conversacionais

**Método para levar o problema de um cliente até um agente de IA no WhatsApp que foi desenhado, medido e publicado, em que o modelo lê e redige e o código decide e executa.**
É o framework de agentes (portes M e G) da família MP AI Platform.

> **In English.** A framework for building production conversational AI agents on WhatsApp (DeskRio, n8n or a Python service, models through OpenRouter). Every message runs through six stages with fixed contracts: Entry, Interpret, Investigate, Resolve, Clarify, Transfer. LLMs read messages into structured, quote-backed JSON and write replies; deterministic code validates, decides and executes. A project goes through a mandatory discovery and design stage (Etapa 0) with a signed gate before any prompt or code: client discovery, data map, an Excalidraw architecture board, channel decisions (official WhatsApp API vs. mirrored number, 24-hour window, business hours, handoff, state expiry, data retention), a test plan and a security review. Quality comes from an error suite where every bug becomes a YAML case, a gold set that decides models and components, and mandatory security cases (OWASP LLM 2026 and agentic Top 10). The repository holds the complete framework as a single document, a model comparison page and a small runnable Python reference of the decision layer and channel rules.

Framework v3 · revisão de 30/11/2026 · fonte original no Notion, exportada para [`docs/FRAMEWORK.md`](docs/FRAMEWORK.md) · aplicado em agentes de atendimento em produção (clínicas, varejo, distribuição B2B, hotelaria e serviços).

---

## Sumário

1. [Para que serve](#1-para-que-serve)
2. [Como funciona em um minuto](#2-como-funciona-em-um-minuto)
3. [Como um agente nasce: as etapas do projeto](#3-como-um-agente-nasce-as-etapas-do-projeto)
4. [Canal e regras externas: decididos na Etapa 0](#4-canal-e-regras-externas-decididos-na-etapa-0)
5. [Obrigatórios de todo agente](#5-obrigatórios-de-todo-agente)
6. [Classe de risco](#6-classe-de-risco)
7. [Qualidade: todo erro vira caso](#7-qualidade-todo-erro-vira-caso)
8. [Segurança](#8-segurança)
9. [Stack de referência](#9-stack-de-referência)
10. [Como usar este repositório](#10-como-usar-este-repositório)
11. [Rodar a implementação de referência](#11-rodar-a-implementação-de-referência)
12. [O que tem aqui](#12-o-que-tem-aqui)
13. [Família MP AI Platform](#13-família-mp-ai-platform)

---

## 1. Para que serve

Agentes de atendimento quebram sempre nos mesmos lugares: o "sim" lido fora da pergunta que ele responde, a correção que não substitui o dado antigo, a transferência que não acontece (ou acontece quando não devia), a equipe que não consegue responder porque a janela do WhatsApp fechou no fim de semana, e o mesmo bug voltando depois de corrigido.

O framework resolve isso com três escolhas:

1. **Contrato fixo por etapa.** O que cada etapa recebe e entrega não muda de cliente para cliente. As peças que cumprem o contrato (modelo, tipo de RAG, orquestrador) mudam, e cada troca é medida.
2. **Decisão em código.** O extrator tem inteligência máxima para ler e autoridade zero para decidir. Transferir, perguntar, executar e gravar são decisões de uma função determinística e testável.
3. **Projeto antes de prompt.** Nenhum prompt ou código é escrito antes da Etapa 0 fechar no gate.

## 2. Como funciona em um minuto

> **O LLM lê e redige. O código valida, decide e executa.**

A cada mensagem, o agente percorre só as etapas que o turno precisa:

```mermaid
flowchart LR
  M([mensagem]) --> B[Entrada<br/>webhook, mídia, buffer, contexto]
  B --> I[1 Interpretar<br/>LLM lê, código valida]
  I --> D{{Decisão<br/>código: regras, estado, política}}
  D -->|precisa de fato| V[2 Investigar<br/>SQL, API ou RAG]
  V --> R[3 Resolver<br/>código executa, LLM redige]
  D -->|sem consulta| R
  D -->|falta dado| E[4 Esclarecer<br/>lacuna: código, pergunta: LLM]
  D -->|risco, pedido ou fora do escopo| T[5 Transferir e fechar<br/>gatilho: código, resumo: LLM]
  E -->|nova mensagem| I
  R --> F([Fechar<br/>resposta entregue, estado salvo])
```

| Etapa | Pergunta que responde | Quem faz o quê |
| --- | --- | --- |
| Entrada | A mensagem está completa e com contexto? | Código; o LLM só converte áudio e imagem em texto |
| 1 Interpretar | O que a pessoa está comunicando? | LLM lê, com citação literal; código valida |
| 2 Investigar | Que fatos ou registros precisam ser consultados? | Código, conectores e recuperação |
| 3 Resolver | O que deve ser feito, dentro das regras? | Código executa; LLM redige só com fatos autorizados |
| 4 Esclarecer | O que falta, e qual é a pergunta de menor esforço? | Código acha a lacuna; LLM formula |
| 5 Transferir e fechar | Quando outra pessoa assume, e como? | Política e máquina de estados; LLM resume |

A Decisão aplica uma ordem fixa de autoridade: evidência determinística, depois o estado da conversa, depois a interpretação do LLM com citação literal; na dúvida, esclarecer. Por baixo de tudo corre a camada de controle: estado por evento, contexto por etapa, traces, evals, modelo reserva e tetos de consumo.

Detalhe completo: [`docs/partes/03-entrada.md`](docs/partes/03-entrada.md) a [`docs/partes/08-transferir-e-fechar.md`](docs/partes/08-transferir-e-fechar.md).

## 3. Como um agente nasce: as etapas do projeto

O projeto segue a **ordem de construção**, sempre nesta sequência:

| # | Passo | O que sai |
| --- | --- | --- |
| 1 | Entender | Cliente, operação, linguagem e restrições, a partir de conversas reais (`PRODUCT.md`, `CONTEXT.md`) |
| 2 | Definir | Problema, objetivo mensurável, regras e o que fica fora do escopo |
| 3 | Desenhar | Canvas e fluxo no Excalidraw (`.excalidraw.json`), extrator, dados e estados, decisões de canal |
| 4 | Validar o desenho | Teste de mesa com no mínimo cinco conversas e o gate da Etapa 0 assinado |
| 5 | Implementar | Uma etapa por vez, com contrato em `docs/stages/` e a suíte rodando depois de cada uma |
| 6 | Testar e evoluir | Gold set, suíte de erros e de segurança, portão de promoção, monitoramento |

Os passos 1 a 4 são a **Etapa 0**. Ela produz nove entregáveis obrigatórios e só fecha com o gate assinado em duas sessões, uma delas de segurança. Por cima, o projeto atravessa as **nove fases do ciclo de vida**:

```mermaid
flowchart LR
  subgraph E0[Etapa 0]
    F1[1 Fundamentos<br/>tipo e autonomia] --> F2[2 Casos de uso<br/>valor e risco] --> F3[3 Componentes] --> F4[4 Stack<br/>ADR] --> F5[5 Design<br/>canvas, fluxo, prompts v0]
  end
  F5 --> F6[6 Build e teste<br/>gold set, suíte verde]
  F6 --> F7[7 Deploy<br/>shadow, canary, go-live]
  F7 --> F8[8 Monitorar<br/>custo, resultado, alertas]
  F8 --> F9[9 Otimizar<br/>versão nova pelo portão]
  F9 -->|novo ciclo| F6
```

![Canvas de Arquitetura do Agente](docs/architecture/diagrams/canvas-agente.png)

O desenho acontece em dois quadros do Excalidraw, os dois obrigatórios em todo projeto:

- **Canvas de Arquitetura do Agente** ([`canvas-agente.excalidraw.json`](docs/architecture/diagrams/canvas-agente.excalidraw.json)): uma coluna por etapa, cada uma com quem faz o quê, a peça escolhida, as candidatas e a segurança da coluna; embaixo, as faixas de core e persona, canal e regras, risco, segredos, controle, modelos, onde roda e gate.
- **Fluxo do agente** ([`fluxo-agente.excalidraw.json`](docs/architecture/diagrams/fluxo-agente.excalidraw.json)): os nove blocos do turno, da Entrada (o Fluxo padrão do n8n) à Saída e à Falha, cada um com post-it (papel, entra, sai), nós, README em [`docs/blocks/`](docs/blocks/README.md) e obrigatórios.

Os dois abrem no VS Code com a extensão Excalidraw ou em excalidraw.com. As imagens são só prévia; a fonte é o `.excalidraw.json`.

![Fluxo do agente](docs/architecture/diagrams/fluxo-agente.png)

Detalhe completo: [`docs/partes/02-etapa-0.md`](docs/partes/02-etapa-0.md).

## 4. Canal e regras externas: decididos na Etapa 0

Seis decisões que nenhum prompt resolve. Viram dado em `docs/conversation/canal.yaml`; o código calcula, o modelo recebe o fato pronto.

| Decisão | Por que importa |
| --- | --- |
| **API oficial ou espelhamento** | Na API oficial vale a janela de 24 horas: fora dela, só template aprovado. Desde 1/10/2026 a resposta dentro da janela também é cobrada por mensagem. Espelhamento não tem janela, mas arrisca o número |
| **Horário humano e janela** | Exemplo: equipe das 7h às 17h, de segunda a sexta. Transferência na sexta às 16h50 com retorno na segunda às 7h: a janela fechou no sábado. O código grava `janela_expira_em` e `proximo_atendimento_humano` no handoff e agenda o template de retomada |
| **Encerramento** | Uma retomada por inatividade, depois encerra; nunca beco sem saída |
| **Expiração do estado** | Cliente que volta dias depois: a pendência é oferecida, não assumida; depois do prazo, conversa nova |
| **Identidade, acesso a humano e escopo** | Diz que é assistente virtual; pedido de humano atendido em qualquer ponto; só fala do negócio (política da Meta de 15/01/2026). Cliente regulado segue o Decreto 13.135/2026: humano das 8h às 20h, sete dias, em todos os níveis |
| **Retenção** | Prazo por tipo de dado e eliminação ao fim do tratamento (LGPD, art. 15 e 16) |

As regras de janela e de expiração estão implementadas e testadas em [`referencia/src/mp_agent/channel.py`](referencia/src/mp_agent/channel.py).

## 5. Obrigatórios de todo agente

Valem para todo agente, sem configuração para desligar. Cada um tem um caso na suíte de segurança e uma linha no gate.

| | Obrigatório | Origem | Caso |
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

## 6. Classe de risco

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

## 7. Qualidade: todo erro vira caso

- **Suíte de erros.** Cada bug, em produção, em eval ou com o cliente, vira um YAML com a menor conversa que o reproduz e a conduta esperada. A suíte inteira roda antes de toda publicação.
- **Gold set.** Peças e modelos concorrem no mesmo conjunto rotulado. O que ganha entra; o que perde fica registrado.
- **Capacidade e regressão têm alvos opostos.** Capacidade mede o que ainda não funciona; regressão fica perto de 100%.
- **Portão de promoção.** Versão nova só entra se passar na suíte, não piorar o gold set e respeitar o teto de custo e latência. Trocar de modelo passa pelo mesmo portão.
- **Métricas de resultado.** Resolvidas sem humano, transferência correta, recontato em 48 h, objetivo cumprido e CSAT, além de custo e latência.
- **Treino sem fine-tuning.** Contexto, conhecimento com mapa de cobertura, orientação por situação, exemplos e evals.

Detalhe: [`docs/partes/14-evals-e-otimizacao.md`](docs/partes/14-evals-e-otimizacao.md) e [`docs/partes/10-construcao-conversacional.md`](docs/partes/10-construcao-conversacional.md).

## 8. Segurança

Vinte casos de segurança obrigatórios (SEC-001 a SEC-020) são escritos antes da primeira linha de código. A seção de segurança cobre limites de confiança, prompt injection, vazamento do prompt, consumo sem limite, segredos em cofre, anonimização antes de chamar modelo, exfiltração, MCP, cadeia de suprimentos e retenção, mapeados para o OWASP Top 10 for LLM Applications 2026, o OWASP Top 10 para Aplicações Agênticas e o OWASP MCP Top 10.

O checklist completo é a **[Matriz de Segurança](https://github.com/mathpr9-code/framework-plataformas/blob/main/docs/seguranca/matriz-de-seguranca.md)** do Framework de Plataformas (seções A a R, prioridades P0 a P3). O gate da Etapa 0 exige a revisão dela assinada.

Detalhe: [`docs/partes/16-seguranca.md`](docs/partes/16-seguranca.md).

## 9. Stack de referência

| Camada | Padrão proposto | Alternativas avaliadas |
| --- | --- | --- |
| Canal | WhatsApp via DeskRio | API oficial ou espelhamento, decidido na Etapa 0 |
| Orquestração | n8n (fluxo padrão de entrada) ou serviço em Python com LangGraph | LangChain 1.x, Microsoft Agent Framework, CrewAI, LlamaIndex |
| Serviço | FastAPI + worker | — |
| Modelos | OpenRouter, com reserva por papel | provedor direto, Azure, Bedrock ([comparação](docs/modelos.md)) |
| Estado e memória | Postgres com pgvector, Valkey/Redis | Supabase, Pinecone, MongoDB |
| Observabilidade | Langfuse | LangSmith, OpenTelemetry, Grafana com OpenLIT |
| Onde roda | n8n no droplet DigitalOcean; serviço próprio na App Platform | Azure Container Apps, AWS ECS |
| Segredos | dotenvx + Bitwarden Secrets Manager | — |

A escolha sai da classe de risco e fica em ADR. Detalhe: [`docs/partes/11-construcao-e-stack.md`](docs/partes/11-construcao-e-stack.md) e [`docs/partes/12-onde-roda-e-deploy.md`](docs/partes/12-onde-roda-e-deploy.md).

## 10. Como usar este repositório

**Para ler o framework.** Comece pelo [`docs/FRAMEWORK.md`](docs/FRAMEWORK.md), de ponta a ponta: as seções se referenciam e uma decisão em uma fase muda as outras. Para navegar por tema no GitHub, use as partes:

| Parte | Arquivo |
| --- | --- |
| Como usar, como funciona, ciclo de vida, mapa | [00](docs/partes/00-como-usar-e-como-funciona.md) |
| Fundamentos e casos de uso | [01](docs/partes/01-fundamentos-e-casos-de-uso.md) |
| Etapa 0 (descoberta, canal, canvas, fluxo, gate) | [02](docs/partes/02-etapa-0.md) |
| Entrada | [03](docs/partes/03-entrada.md) |
| 1 Interpretar | [04](docs/partes/04-interpretar.md) |
| 2 Investigar | [05](docs/partes/05-investigar.md) |
| 3 Resolver | [06](docs/partes/06-resolver.md) |
| 4 Esclarecer | [07](docs/partes/07-esclarecer.md) |
| 5 Transferir e fechar | [08](docs/partes/08-transferir-e-fechar.md) |
| Conduta e persona | [09](docs/partes/09-conduta-e-persona.md) |
| Construção conversacional | [10](docs/partes/10-construcao-conversacional.md) |
| Construção de agentes e stack | [11](docs/partes/11-construcao-e-stack.md) |
| Onde roda e deploy | [12](docs/partes/12-onde-roda-e-deploy.md) |
| Camada de controle | [13](docs/partes/13-camada-de-controle.md) |
| Evals e otimização | [14](docs/partes/14-evals-e-otimizacao.md) |
| Montagem e seleção | [15](docs/partes/15-montagem-e-selecao.md) |
| Segurança | [16](docs/partes/16-seguranca.md) |
| Perguntas em aberto, fontes e origem | [17](docs/partes/17-perguntas-fontes-e-origem.md) |
| Modelos: preços e combinações | [modelos.md](docs/modelos.md) |

**Para construir um agente novo.**

1. Crie o repositório do agente e copie [`docs/FRAMEWORK.md`](docs/FRAMEWORK.md) para `docs/FRAMEWORK.md` dele.
2. Copie os quadros [`canvas-agente.excalidraw.json`](docs/architecture/diagrams/canvas-agente.excalidraw.json) e [`fluxo-agente.excalidraw.json`](docs/architecture/diagrams/fluxo-agente.excalidraw.json) para `docs/architecture/diagrams/` do projeto, com os mesmos nomes, e os READMEs de [`docs/blocks/`](docs/blocks/README.md) para `docs/blocks/`.
3. Abra um agente de código (Claude Code, por exemplo) e cole o **prompt de partida** da seção "Como usar este documento" ([parte 00](docs/partes/00-como-usar-e-como-funciona.md)), preenchendo cliente, canal, objetivo, material e onde roda.
4. O agente conduz a Etapa 0 um passo por vez e para em cada saída para aprovação. Nada de prompt ou código antes do gate.
5. Depois do gate, uma etapa por vez, com o contrato em `docs/stages/` lido antes e a suíte rodada depois.

**Para atualizar este repositório.** O texto nasce no Notion e é exportado para `docs/FRAMEWORK.md`. Depois de exportar, gere as partes:

```bash
python scripts/dividir_framework.py
```

Os quadros são gerados por código, para que o desenho e a prévia nunca divirjam:

```bash
cd scripts/diagramas
python canvas_agente.py && python fluxo_agente.py   # escreve os .excalidraw.json
rsvg-convert -z 1.5 /tmp/canvas-agente.svg -o ../../docs/architecture/diagrams/canvas-agente.png
rsvg-convert -z 1.2 /tmp/fluxo-agente.svg -o ../../docs/architecture/diagrams/fluxo-agente.png
```

Quem editar um quadro direto no Excalidraw passa a manter o arquivo à mão; nesse caso, exporte a prévia pelo próprio Excalidraw.

## 11. Rodar a implementação de referência

[`referencia/`](referencia/) é uma implementação pequena, em Python, de três ideias do framework:

- **A Decisão como função pura** (`decide()`): recebe a interpretação, o estado e a conversa e devolve uma conduta. Sem LLM, sem I/O.
- **As regras de canal** (`channel.py`): janela de 24 horas na transferência, próximo atendimento humano pelo calendário e expiração do estado.
- **A suíte de erros como dado**: cada caso é um YAML; um único executor roda todos.

Requisitos: Python 3.10 ou mais novo.

```bash
cd referencia
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest -v
```

Saída esperada: 15 testes passando (10 casos da suíte de erros e de segurança e 5 das regras de canal).

## 12. O que tem aqui

```txt
README.md                         este arquivo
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
scripts/
  dividir_framework.py            gera docs/partes/ a partir do FRAMEWORK.md
  diagramas/                      gera os dois quadros (.excalidraw.json) e as prévias
referencia/                       implementação de referência em Python
  src/mp_agent/                   contratos, decisão e regras de canal
  tests/                          suíte de erros em YAML e testes das regras de canal
```

## 13. Família MP AI Platform

| Porte | Para quem | Repositório |
| --- | --- | --- |
| P · Chatbot | Empresa pequena: dúvidas, coleta de dados, transferência | [framework-chatbot](https://github.com/mathpr9-code/framework-chatbot) |
| M e G · Agentes de IA | Atendimento que consulta sistemas, executa processos e resolve sozinho | este |
| Plataformas | Framework para construir plataformas, com a Matriz de Segurança | [framework-plataformas](https://github.com/mathpr9-code/framework-plataformas) |

O chatbot é escolhido por um teste de 8 perguntas; um "sim" em qualquer uma manda o cliente para este framework.

---

**Autor:** Matheus Pereira Ribeiro · AI Automation Engineer · [LinkedIn](https://www.linkedin.com/in/matheuspereiraribeiro) · [GitHub](https://github.com/mathpr9-code)

Licença: [CC BY 4.0](LICENSE) para todo o repositório (texto, diagramas e código). Pode copiar, adaptar e usar, inclusive comercialmente, desde que dê o crédito a Matheus Pereira Ribeiro, indique o link deste repositório e diga se fez alterações. Exemplos e casos usam dados fictícios; nenhum dado de cliente está neste repositório.

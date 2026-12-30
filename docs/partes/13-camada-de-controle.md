> Parte do [framework MP-AI](../../README.md). Gerada de [`docs/FRAMEWORK.md`](../FRAMEWORK.md), o documento único: edite lá, não aqui.

# Camada de controle — orquestração, contexto, estado e observabilidade

## Orquestração: escolha pela necessidade

| Necessidade | Peça | Observação |
| --- | --- | --- |
| Sequência conhecida, poucos desvios | Pipeline ou workflow visual (n8n) | Decisão em um nó de código testável, não espalhada em IFs |
| Estado que sobrevive entre turnos | Estado em banco, lido e gravado por evento | Independe do orquestrador |
| Pausa para humano e retomada do ponto exato | Workflow com checkpoint e interrupção (ex.: LangGraph) | É o que TR3 exige |
| Laço cujo fim depende do resultado | Laço limitado, com teto de passos | É o que RES5 e INV7 exigem |
| Testar a decisão sem chamar modelo | Decisão como função pura: estado mais observação entra, conduta sai | Vale para qualquer orquestrador |

LangGraph é orquestração; GraphRAG é recuperação; LangChain é biblioteca de componentes. Nenhum dos três é uma arquitetura.

## Contexto por etapa

| Bloco de contexto | Extrator | Redator | Agente de investigação (se houver) |
| --- | --- | --- | --- |
| Definição dos campos e exemplos contrastivos | Sim | Não | Não |
| Glossário do domínio | Sim | Só termos de fala | Sim |
| Turnos além da última fala (para o extrator, só com medição no gold set) | Sim | Últimos, para tom e continuidade | Só a pergunta resolvida |
| Expectativa aberta e última fala enviada | Leitura (só para traduzir) | Não | Não |
| Agenda de assuntos e lista fechada de alvos | Não (vai à ligação e ao Investigar, em código) | Só o assunto ativo e os anúncios, pela orientação | Só o assunto ativo |
| Regras de negócio e política | Não | Não; chegam como ato | Não |
| Evidências recuperadas | Não | Só os fatos permitidos | Sim |
| Persona e tom | Não | Sim | Não |
| Lista de ferramentas | Não | Não | Sim, fechada |

O envelope de contexto é montado por código e versionado. Ele carrega: conversa (id, tenant, canal), turno atual com texto original, histórico selecionado com autor e ordem, referências abertas, estado em leitura, e metadados de cobertura (histórico completo ou truncado, turnos ausentes, método de seleção). Conteúdo estável vai primeiro, para aproveitar cache. Texto do cliente e conteúdo recuperado entram como dado, nunca como instrução. Histórico não é base de conhecimento, e resumo não substitui a mensagem original.

## Estado

Quatro coisas diferentes, que não devem ser tratadas como "memória":

| Tipo | O que guarda | Regra |
| --- | --- | --- |
| Histórico bruto | O que foi dito, em ordem | Fonte de auditoria; nunca reescrito |
| Estado conversacional | Por assunto: situação, pontas, fatos ditos, campos coletados; na conversa: assunto ativo, última fala enviada, expectativa aberta, versão | Muda só por efeito de expectativa com ligação conferida ou por guarda satisfeita |
| Estado de execução | Ações, transferências, entregas | Controlado pelo sistema |
| Memória de longo prazo | Preferências e fatos entre sessões | Política de retenção e correção |

O estado muda por eventos explícitos (mensagem recebida, assunto aberto, ponta respondida, expectativa cumprida ou substituída, assunto resolvido, campo preenchido ou corrigido, ação confirmada e executada, transferência anunciada e aceita, lacuna de cobertura aberta, conversa encerrada). O turno é uma função: estado anterior mais mensagem (com a tradução e os apontamentos gravados) dá estado novo e saídas; é o fator 12 dos 12-Factor Agents e o registro só de acréscimo do event sourcing. Cada evento leva id, turno de origem, tipo, autor, versão esperada do estado e chave de idempotência, para que duplicata e evento atrasado não corrompam o estado; versão diferente da lida no início do turno não grava (F5). O extrator traduz e o modelo da ligação aponta; nenhum dos dois grava direto. Três tabelas: mensagens (a transcrição, com autor e origem), turnos (o registro, uma linha por turno) e o estado por conversa e por assunto; os mesmos `conversa_id` e `turno_id` em todas, no trace do Langfuse e na tabela de alertas.

Expiração: o estado conversacional tem prazo, definido em `docs/conversation/canal.yaml`. Quando o cliente volta depois do prazo, o evento "conversa expirada" é aplicado antes da mensagem nova; a pendência antiga é oferecida, não assumida, e dado confirmado antigo é reconfirmado antes de qualquer ação. A tabela está em "Canal e regras externas", na Etapa 0.

## Ferramentas

Cada ferramenta registrada documenta: finalidade, schema de entrada e saída, escopo e autorização, pré-condições, efeito externo e reversibilidade, timeout, retry, idempotência e compensação. Function calling é o modelo pedindo uma função; a aplicação valida, aplica a política e executa.

## Confiabilidade do modelo — reserva, prazo e versão fixa

Provedor cai, devolve 429 ou demora. O agente não pode depender da sorte do provedor naquele minuto.

| Peça | Regra | Onde fica |
| --- | --- | --- |
| Modelo reserva por papel | Extrator, redator, transcrição e visão têm cada um um principal e um reserva. Nos papéis de texto e de imagem, o reserva é o outro modelo da dupla (Haiku 5.5 ou Gemini 3.5 Flash-Lite), que é de outro provedor. Na OpenRouter, o array `models` tenta em ordem em caso de 429, indisponibilidade, moderação ou contexto estourado | `config/modelos.yaml` |
| Reserva testado | O reserva passa pelo mesmo gold set e pela suíte de segurança antes de entrar. Reserva não testado não é reserva | Portão de promoção |
| Nova tentativa | 429 e 5xx: uma nova tentativa com espera curta, depois o reserva. Schema inválido não é erro de provedor: segue os padrões de reparo | Código do cliente do modelo |
| Orçamento de latência | Contado a partir do fechamento do buffer. Ponto de partida: interpretar 2 s, investigar 2 s, redigir 3 s, envio 1 s; p95 do turno até 8 s. Calibrar com duas semanas de dados | Trace, por span |
| Sinal de "digitando" | Enviado ao fechar o buffer, quando o canal ou a DeskRio permitir. Se o turno passar de duas vezes o orçamento, o agente manda uma vez "Só um instante, estou conferindo"; acima de 30 s, é falha técnica e a conduta é transferir | Código de envio |
| Versão fixa | O modelo é identificado pelo id com versão ou data, nunca por apelido que muda sozinho. Trocar o modelo é mudar o agente: nova linha na ficha de versões, gold set e suíte de segurança antes de publicar | `config/modelos.yaml` e ficha de versões |
| Teto de preço | `max_price` na OpenRouter, para que o reserva não custe mais do que o aceito | `config/modelos.yaml` |
| Chave geral | Uma flag por cliente desliga o agente e manda toda conversa para humano, sem deploy | Banco ou config remota |

## Observabilidade

Um trace por turno, um span por etapa. A ferramenta é o Langfuse Cloud, obrigatória em todo agente (decisão de 28/12/2026; ver "Implementação do Langfuse"); LangSmith e OpenTelemetry puro ficam como comparação.

| Por span | Por quê |
| --- | --- |
| Versão do prompt, do schema e do modelo | Saber o que mudou quando a métrica mudar |
| Contexto entregue e saída bruta | Reproduzir a falha e virar caso de regressão |
| Resultado da validação por código | Separar erro de modelo de erro de contrato |
| Conduta decidida e regra que disparou | Auditar a decisão sem ler prompt |
| Tokens, custo, latência | Orçamento por etapa |

Telemetria operacional e conteúdo de conversa ficam em registros separados; o conteúdo é restrito, minimizado e com retenção definida.

## Observabilidade na prática: LangSmith, Langfuse e OpenTelemetry

A unidade de registro é a mesma nas duas plataformas: um **trace** por turno, com um passo por etapa, agrupado por conversa. No Langfuse o agrupamento se chama sessão; no LangSmith, thread.

| Necessidade do framework | LangSmith | Langfuse |
| --- | --- | --- |
| Trace do turno com todos os passos | Runs e traces | Trace composto de observações (chamadas de LLM, ferramentas, recuperação, guardrails) |
| Agrupar por conversa | Threads | Sessões |
| Nota por turno, passo ou conversa | Feedback e avaliadores | Scores numéricos, categóricos ou booleanos em trace, observação, sessão ou experimento |
| Transformar trace de produção em caso de teste | Datasets a partir de runs | "Add to dataset" em qualquer observação |
| Rodar suíte contra uma versão | Experimentos em datasets (avaliação offline) | Experimentos em datasets |
| Avaliar tráfego real | Avaliadores online por regra, também no nível da thread | Juiz LLM e avaliadores de código em tráfego ao vivo |
| Revisão humana estruturada | Filas de anotação | Filas de anotação |
| Versionar prompt | Prompts e playground | Gestão de prompts com versões e rótulos buscados em runtime |
| Hospedagem | Nuvem ou auto-hospedado | Código aberto, auto-hospedável |

Fontes: [LangSmith — Evaluation concepts](https://docs.langchain.com/langsmith/evaluation-concepts), [Langfuse — Docs](https://langfuse.com/docs), [Langfuse — Tracing](https://langfuse.com/academy/tracing.md), [Langfuse — Clarifications](https://langfuse.com/resources/engineering/clarifications.md). A tabela compara o que cada documentação descreve; não é um teste lado a lado.

No framework a escolha está feita: Langfuse Cloud, obrigatório em todo agente (decisão de 28/12/2026). A tabela fica como comparação; outra ferramenta só entra com decisão do Matheus registrada.

O que instrumentar, independente da ferramenta:

1. Um trace por turno, com id da conversa como sessão ou thread.
2. Um passo por etapa: contexto montado, extrator, validação, decisão, busca, redator, verificador, entrega.
3. Em cada passo de modelo: versão do prompt, modelo exato, tokens, custo, latência.
4. A conduta decidida e a regra que disparou, como metadado do trace.
5. Scores automáticos por turno: validação do extrator, resultado do verificador, ação confirmada.
6. Marca de ambiente (desenvolvimento, staging, produção) e de versão do agente.

O circuito de melhoria que as duas documentações descrevem é o mesmo: traçar, monitorar, montar datasets a partir de produção, experimentar, avaliar, e recomeçar. No framework, é o que alimenta a suíte de erros.

**OpenTelemetry.** As convenções semânticas de GenAI dão nomes padronizados a operações como `invoke_agent`, `execute_tool`, `chat` e `retrieval`, e a atributos como modelo e uso de tokens. Elas ainda estão em status de desenvolvimento, sem versão estável, e o conteúdo de prompts e respostas só é gravado quando habilitado. Consequência prática: fixar a versão da instrumentação e contar com renomeações. Esta descrição vem de resumos de terceiros publicados em 2026; confira na [especificação](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-spans.md) antes de adotar.

## Monitoramento em produção

Fase 8 do ciclo de vida. "Observabilidade" diz o que instrumentar. Esta seção diz o que olhar todo dia, quando alguém deve ser avisado e o que vai para o relatório do cliente.

### O que monitorar

| Item | Métrica | Fonte | Ferramenta | Quando olhar |
| --- | --- | --- | --- | --- |
| Logs | Log estruturado por turno, com id da conversa e versão | api e worker | Logs da plataforma, Langfuse | Ao investigar |
| Performance | Latência p50 e p95 do turno e de cada etapa | Trace | Langfuse; Grafana para infraestrutura | Diário |
| Uso | Conversas, turnos, conversas por cliente e por canal | Banco e trace | Langfuse, painel próprio | Diário |
| Erros | Erro de ferramenta, schema inválido, timeout, falha de entrega | Trace e outbox | Langfuse, alertas | Contínuo |
| Feedback do usuário | Sinais implícitos e explícitos (abaixo) | Conversa e DeskRio | Scores do Langfuse | Semanal |
| Custo | Custo por turno, por conversa, por cliente e por modelo | Trace (tokens × preço) | Langfuse; painel de custo do provedor | Diário |
| Alertas | Limiares da tabela abaixo | Todos acima | Langfuse, Grafana | Contínuo |
| Auditoria | Quem fez o quê, quando, em qual versão | Registro de auditoria | Banco | Sob demanda |
| Relatório | Resumo por cliente | Todos acima | Relatório semanal | Semanal |
| Resultado | Resolvidas sem humano, transferência correta, recontato pelo mesmo assunto em 48 h, objetivo cumprido (agendamento feito, pedido concluído), CSAT | Estado, handoff e DeskRio | Painel próprio, scores do Langfuse | Semanal |
| Controle do turno | Resposta sem dado no pacote, estado alterado sem efeito conferido ou guarda, fecho ou transferência por marca não conferida, lacunas de cobertura, ligações por âncora sem modelo, "não sei" desnecessário, repetição, descartes por turno obsoleto, mensagens depois de humano assumir | Máquina de estados, pacote do cliente e verificador | Langfuse, painel próprio | Diário |
| Canal | Transferências com a janela fechando antes do retorno, templates de retomada enviados e respondidos, tempo até o aceite humano | Pacote de handoff e envio | Painel próprio | Semanal |
| Reserva e tetos | Turnos atendidos pelo modelo reserva, conversas que bateram teto de turnos ou de custo | Trace | Langfuse, alertas | Diário |

### Ferramentas e divisão de papéis

| Ferramenta | Papel | O que já traz |
| --- | --- | --- |
| Langfuse | Qualidade e custo por turno | Traces, custo por usuário e por modelo, scores, feedback, datasets, alertas por Slack, GitHub Actions ou webhook quando uma métrica cruza o limiar |
| Grafana + OpenLIT | Saúde da infraestrutura e SLO | OpenLIT gera traces e métricas em OpenTelemetry; o Grafana Cloud tem painéis prontos de GenAI, avaliações e banco de vetores, e alertas |
| Application Insights | Infraestrutura no Azure | Telemetria com OpenTelemetry, alertas do Azure Monitor |
| CloudWatch e AgentCore Observability | Infraestrutura e agente na AWS | Logs, métricas, alarmes e traces do agente no AgentCore |
| Painel da plataforma de IA da DigitalOcean | Custo da inferência serverless | Custo estimado e tokens por modelo e por chave, atualizados a cada 10 minutos |

Langfuse responde se o agente está bom e quanto custa. Grafana responde se a máquina está de pé. Os dois recebem os dados por OpenTelemetry, então adotar o Grafana não muda a instrumentação.

### Observabilidade por classe de risco e custo

Regra: **uma ferramenta de tracing padrão para todos os agentes: Langfuse Cloud.** Assim o time aprende uma só e compara agentes no mesmo lugar. O que muda por classe de risco é o plano (Hobby ou Core). Self-host não é opção padrão: só entra quando o contrato do cliente exige que o dado não saia da infraestrutura dele, e aí é decisão registrada. Grafana não substitui o tracing de LLM: ele mostra a saúde da infraestrutura e entra quando há serviço próprio com mais de um processo.

| Ferramenta | Licença e hospedagem | Custo (consultado em 23/11/2026) | Quando usar |
| --- | --- | --- | --- |
| Langfuse Cloud Hobby | Nuvem | Grátis: 50 mil unidades por mês (traces, observações e scores), 30 dias de dados, 2 usuários | Risco baixo |
| Langfuse Cloud Core | Nuvem | US$ 29 por mês com 100 mil unidades; US$ 8 a cada 100 mil extras; 90 dias; usuários ilimitados | Risco moderado |
| Langfuse self-host | MIT; Docker Compose ou Kubernetes, com Postgres e ClickHouse | Licença grátis e sem limite de uso; paga a infraestrutura e a operação | Só por exigência contratual de dado na infraestrutura do cliente; não é padrão |
| LangSmith | Nuvem; self-host só no Enterprise | Developer grátis (1 usuário, 5 mil traces por mês); Plus US$ 39 por usuário com 10 mil traces; extra a US$ 2,50 por mil traces | Só comparação: não é opção no framework |
| Arize Phoenix | Source-available (Elastic License 2.0, não é licença OSI); self-host em um container | Grátis no self-host | Só comparação: não é opção no framework |
| Grafana + OpenLIT | Grafana OSS self-host ou Grafana Cloud | Confira o plano do Grafana Cloud | Infraestrutura e SLO, a partir do risco moderado com serviço próprio |

Conta rápida: no Langfuse, um turno com oito passos instrumentados gasta cerca de dez unidades. O Hobby cobre perto de 5 mil turnos por mês; acima disso, o agente passa ao plano Core.

Fontes: [Langfuse — Pricing](https://langfuse.com/pricing), [Langfuse — Self-host pricing](https://langfuse.com/pricing-self-host), [LangSmith — Pricing](https://www.langchain.com/pricing), [Arize Phoenix](https://arize.com/docs/phoenix).

Fontes: [Langfuse — Docs](https://langfuse.com/docs), [Grafana AI Observability](https://grafana.com/docs/grafana-cloud/observe-and-act/monitor-applications/ai-observability/introduction.md).

### Implementação do Langfuse

Obrigatória em todo agente (decisão de 28/12/2026). O Langfuse Cloud é onde a conversa é aberta, a versão é comparada e a tradução e a ligação são medidas; sem ele, o registro do turno existe no banco mas não dá para olhar. São duas metades, e o texto abaixo segue essa divisão: **observabilidade** (sessão, trace, observação, usuário, tags) responde o que aconteceu; **evaluation** (scores, datasets, experimentos, juiz, anotação) responde se foi bom e se a versão nova é melhor. As duas se encontram pelo mesmo id: todo agente tem um `agente_id` fixo (o slug do repositório), que vai como tag em todo trace e como prefixo dos nomes de prompt, dataset e evaluator; é por ele que a melhoria contínua de um agente é lida sem misturar com a de outro. Um projeto do Langfuse por cliente; os ids `conversa_id` e `turno_id` do registro do turno são os mesmos no Langfuse.

**Observabilidade: como o turno vira trace.** O Langfuse organiza os dados em sessão, trace e observação, e a sessão é o agrupamento recomendado para conversa de vários turnos. O mapeamento do framework:

| Framework | Langfuse | Como |
| --- | --- | --- |
| Conversa | Sessão | `session_id` = `conversa_id` |
| Turno | Trace, com nome `turno` | id do trace = `turno_id`; `user_id` = id pseudonimizado do contato; tags: `agente_id`, canal e versão do agente |
| Etapa | Observação filha do trace: `span` para código, `generation` para chamada de modelo | Um por etapa: `carregar_contexto`, `traduzir` (generation), `ligar`, `investigar`, `decidir`, `redigir` (generation), `verificar_redacao`, `enviar` |
| Registro do turno | `metadata` do trace e das observações | Tradução bruta e verificação na observação `traduzir`; ligações com alvo, âncora e marca na `ligar`; árvore por assunto e lacunas na `investigar`; guarda e orientação na `decidir`; agenda antes e depois no trace |
| Versões | `metadata` e o rótulo do prompt | Versão do agente, do schema e do pacote do cliente no trace; versão do prompt vem do próprio Langfuse (abaixo) |

Metadata leva o registro pseudonimizado; o texto do cliente entra só na entrada e saída das observações, com a retenção do plano. `user_id`, `session_id`, tags e metadata ficam em todas as observações do trace; os SDKs propagam.

**Evaluation: os scores que o código grava a cada turno.** Score é o objeto de avaliação do Langfuse: numérico, categórico, booleano ou texto, preso a um trace, uma observação, uma sessão ou uma rodada de dataset, com `source` `API`, `EVAL` ou `ANNOTATION` conforme a origem. Cada score abaixo tem um `ScoreConfig` criado no projeto antes do primeiro agente, para que o nome e o tipo não variem entre agentes.

| Score | Tipo | Onde | Quem grava |
| --- | --- | --- | --- |
| `traducao_reprovada` | booleano | observação `traduzir` | código, na F4 |
| `marca_nao_conferida` | numérico (quantas no turno) | trace | código, na F4b |
| `lacuna_cobertura` | categórico (`sem_tipo`, `sem_dado`, `nenhuma`) | trace | código, no Investigar |
| `redacao_reprovada` | booleano | observação `redigir` | código, na F8 |
| `guarda` | categórico (G0 a G8) | trace | código, na Decisão |
| `resolvida_sem_humano` | booleano | sessão | código, ao fechar a conversa |
| `feedback_cliente` | categórico | sessão | código, a partir do sinal do canal |
| `leitura_correta` | booleano | trace | revisão humana, pela fila de anotação |

É por esses scores que as métricas da máquina de estados e os alertas da tabela abaixo são calculados; nenhum deles vem de juiz LLM.

**Prompts com rótulo.** O prompt do extrator e o do redator vivem no Langfuse, buscados em runtime pelo rótulo. Sem rótulo e sem versão, o SDK busca a versão com o rótulo `production`; rótulo inexistente dá erro, a não ser que haja um prompt de reserva. O SDK guarda o prompt em cache local (60 segundos por padrão) e devolve o de reserva quando a primeira busca falha. Regras do framework: `production` e `staging` são rótulos protegidos no projeto; promover ou voltar uma versão é mover o rótulo, sem deploy; o prompt de reserva no repositório é a última versão aprovada, nunca um texto diferente; o trace registra a versão do prompt usada. No n8n, o nó oficial `@langfuse/n8n-nodes-langfuse` busca o prompt por rótulo (instalado em Settings > Community Nodes no n8n próprio).

**Juiz LLM e datasets.** Os evaluators do Langfuse rodam sobre observações (tráfego ao vivo) ou sobre experimentos em datasets; o de nível de trace é legado. O juiz avalia a redação (tom, piso de hospitalidade, fidelidade à orientação) na observação `redigir`, em amostra; nunca a tradução nem a ligação, que são medidas por âncora e pela suíte. Juiz só calibrado contra rótulo humano (regra 7). O gold set do passo 0.8 vive como dataset do Langfuse (um item por turno, com a tradução e a ligação esperadas); cada versão de prompt ou de modelo roda como experimento contra ele, e a comparação entre experimentos é o registro da rodada em `docs/evals/rodadas/`. Trace de produção com score negativo vai para o dataset com "Add to dataset" e para a fila de anotação.

**Volume para aprendizado de máquina.** O mesmo acúmulo serve a mais do que medir: quando um agente tem turnos anotados em quantidade (a ordem é de dois a três meses de produção, conforme o volume do cliente e o modelo), o dataset vira base de fine-tuning do extrator e do redator (ver a peça I9 e a regra 6 do Interpretar: só com gold set estável). O limiar entra como alerta na tabela abaixo, por `agente_id`, para que o aviso chegue e a decisão seja tomada com o número na mão, não de memória.

**Tracing a partir do n8n.** Não há integração nativa de tracing do n8n no Langfuse. Enquanto a etapa roda no n8n, o trace vem por uma de duas vias: OpenRouter com Broadcast (as chamadas de modelo chegam como generations) e o nó HTTP gravando o trace do turno e os scores pela API pública ao fim do turno, com os ids do registro. Quando o motor roda em serviço próprio, o SDK instrumenta direto.

Fontes (consultadas em 28/12/2026): [Langfuse — Data model](https://langfuse.com/docs/observability/data-model.md), [Langfuse — Scores data model](https://langfuse.com/docs/evaluation/scores/data-model.md), [Langfuse — Prompt version control](https://langfuse.com/docs/prompt-management/features/prompt-version-control.md), [Langfuse — Caching](https://langfuse.com/docs/prompt-management/features/caching.md), [Langfuse — Prompt label not found](https://langfuse.com/faq/all/prompt-label-not-found.md), [Langfuse — LLM-as-a-Judge](https://langfuse.com/docs/evaluation/evaluation-methods/llm-as-a-judge.md), [Langfuse — Evaluation concepts](https://langfuse.com/docs/evaluation/core-concepts.md), [Langfuse — n8n node](https://langfuse.com/docs/prompt-management/features/n8n-node.md), [Langfuse — n8n integration](https://langfuse.com/integrations/no-code/n8n.md).

### Alertas iniciais

Pontos de partida. Calibrar com duas semanas de dados reais de cada cliente.

| Condição | Limiar inicial | Ação |
| --- | --- | --- |
| Erro de ferramenta | Acima de 5% dos turnos em 15 minutos | Avisar; checar a integração do cliente |
| Latência p95 do turno | Acima de 20 segundos por 15 minutos | Avisar; checar provedor de modelo e fila |
| Mensagens paradas na fila | Mais antiga com mais de 2 minutos | Avisar já; risco de mensagem sem resposta |
| Falha definitiva na outbox | Qualquer uma | Avisar já; acionar o protocolo de entrega |
| Schema inválido do extrator | Acima de 2% dos turnos em 1 hora | Avisar; possível troca de comportamento do modelo |
| Custo diário por cliente | Acima de 150% da média dos últimos 7 dias | Avisar; checar laço ou volume anormal |
| Taxa de transferência | Acima de 2 vezes a média semanal | Avisar; checar regressão de versão |
| Score do verificador | Queda de 10 pontos percentuais na semana | Revisar amostra; abrir casos na suíte |
| Lacuna de cobertura repetida | O mesmo assunto sem tipo ou sem dado três vezes em 7 dias | Fila de revisão: entrada nova no pacote ou destino para a equipe |
| Volume para aprendizado | Por `agente_id`: 2 mil turnos com `leitura_correta` anotada, ou 90 dias de produção | Avisar o Matheus; abrir a decisão de fine-tuning com o dataset do agente |
| Marca não conferida | Acima de 20% dos turnos em 1 dia | Revisar dicionário de formas e termos do pacote; abrir casos na suíte |
| Resíduo de tradução | Texto com conteúdo fora dos trechos acima de 5% dos turnos em 1 dia | Revisar o extrator; possível troca de comportamento do modelo |

A tabela de alertas é uma tabela no banco, com tipo (lacuna de cobertura, resíduo, fonte indisponível, marca não conferida, forma nova confirmada pelo cliente), trecho literal, `conversa_id`, `turno_id` e situação (aberta, em revisão, virou entrada, descartada). Um agente diário lê as abertas, agrupa as repetidas e propõe o destino de cada grupo; não altera o pacote do cliente nem a suíte. Uma pessoa aprova a entrada nova no pacote (tipo de assunto, forma conferida, termo) e o caso novo na suíte de erros. É o ciclo de calibração: registro do turno → tabela de alertas → agente diário → revisão humana → pacote e suíte.

### Feedback do usuário

| Tipo | Sinal | Como registrar |
| --- | --- | --- |
| Implícito | Cliente repete a pergunta, diz que não entendeu, pede humano, abandona no meio do processo | Regra em código grava score negativo no trace |
| Explícito | Pesquisa curta no fim da conversa | Score no trace e na sessão |
| Humano | Atendente marca no DeskRio que a IA errou | Score com motivo; vai para a fila de anotação |

Todo score negativo com motivo vira candidato a caso da suíte de erros, pelo ciclo de "Suíte de erros".

### Relatório semanal por cliente

| Indicador | Valor | Comparação com a semana anterior |
| --- | --- | --- |
| Conversas atendidas |  |  |
| Resolvidas sem humano |  |  |
| Transferências, por motivo |  |  |
| Custo total e por conversa |  |  |
| Latência p95 |  |  |
| Erros novos (viraram casos) |  |  |
| Mudanças publicadas (versões) |  |  |

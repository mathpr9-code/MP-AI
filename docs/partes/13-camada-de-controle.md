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
| Turnos relevantes da conversa | Sim | Últimos, para tom e continuidade | Só a pergunta resolvida |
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

Um trace por turno, um span por etapa. A ferramenta (LangSmith, Langfuse, OpenTelemetry) é escolha de stack.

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

Como escolher: o que já está na stack, se os dados podem sair da sua infraestrutura, e se o time vai versionar prompt na mesma ferramenta. A escolha é um ADR como qualquer outra peça.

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

Regra: **uma ferramenta de tracing padrão para todos os agentes: Langfuse.** Assim o time aprende uma só e compara agentes no mesmo lugar. O que muda por classe de risco é o plano e se ela roda na nuvem ou na infraestrutura da MP. Grafana não substitui o tracing de LLM: ele mostra a saúde da infraestrutura e entra quando há serviço próprio com mais de um processo.

| Ferramenta | Licença e hospedagem | Custo (consultado em 23/11/2026) | Quando usar |
| --- | --- | --- | --- |
| Langfuse Cloud Hobby | Nuvem | Grátis: 50 mil unidades por mês (traces, observações e scores), 30 dias de dados, 2 usuários | Risco baixo |
| Langfuse Cloud Core | Nuvem | US$ 29 por mês com 100 mil unidades; US$ 8 a cada 100 mil extras; 90 dias; usuários ilimitados | Risco moderado |
| Langfuse self-host | MIT; Docker Compose ou Kubernetes, com Postgres e ClickHouse | Licença grátis e sem limite de uso; paga a infraestrutura e a operação | Risco alto, ou quando o dado não pode sair da infraestrutura |
| LangSmith | Nuvem; self-host só no Enterprise | Developer grátis (1 usuário, 5 mil traces por mês); Plus US$ 39 por usuário com 10 mil traces; extra a US$ 2,50 por mil traces | Alternativa quando o time usa o ecossistema LangChain inteiro (deploy, LangGraph) |
| Arize Phoenix | Source-available (Elastic License 2.0, não é licença OSI); self-host em um container | Grátis no self-host | Alternativa self-host leve |
| Grafana + OpenLIT | Grafana OSS self-host ou Grafana Cloud | Confira o plano do Grafana Cloud | Infraestrutura e SLO, a partir do risco moderado com serviço próprio |

Conta rápida: no Langfuse, um turno com oito passos instrumentados gasta cerca de dez unidades. O Hobby cobre perto de 5 mil turnos por mês; acima disso, o agente já passa ao plano Core ou vai para self-host. O Langfuse self-host roda no mesmo droplet do n8n só nos riscos baixo e moderado; no risco alto, em máquina própria.

Fontes: [Langfuse — Pricing](https://langfuse.com/pricing), [Langfuse — Self-host pricing](https://langfuse.com/pricing-self-host), [LangSmith — Pricing](https://www.langchain.com/pricing), [Arize Phoenix](https://arize.com/docs/phoenix).

Fontes: [Langfuse — Docs](https://langfuse.com/docs), [Grafana AI Observability](https://grafana.com/docs/grafana-cloud/observe-and-act/monitor-applications/ai-observability/introduction.md).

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

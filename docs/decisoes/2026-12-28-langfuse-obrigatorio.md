# Langfuse Cloud é obrigatório no framework

**Data:** 28/12/2026
**Quem decidiu:** Matheus

## Decisão

A implementação do Langfuse deixa de ser escolha de stack e passa a ser obrigatória em todo agente construído com o framework: é a ferramenta de observabilidade e de evaluation. A forma é o **Langfuse Cloud** (plano Hobby ou Core conforme a classe de risco), não self-hosted; o self-host sai da tabela de planos como opção padrão e fica só como nota para cliente com exigência de dados no próprio servidor.

O framework já traz a regra "uma ferramenta de tracing padrão para todos os agentes: Langfuse", os planos por classe de risco, as métricas, o A/B por rótulo e a fila de anotação. A parte de implementação está na seção "Implementação do Langfuse" da camada de controle (escrita em 28/12), dividida em observabilidade e evaluation, com `agente_id` em todo trace para ler a melhoria contínua por agente:

- instrumentação do turno: trace por turno, sessão por conversa, um span por etapa (extrator, ligação, investigar, redator), com a tradução, as ligações (âncora ou marca não conferida), o efeito da expectativa, a guarda que decidiu e a agenda antes e depois em metadata;
- scores: marca não conferida, lacuna de cobertura, verificador do redator, feedback do cliente;
- prompt management com labels (production, staging, archive) e rollback;
- juiz LLM calibrado contra rótulo humano e datasets de regressão ligados ao gold set;
- volume para aprendizado de máquina como alerta por agente (ordem de dois a três meses de produção), para abrir a decisão de fine-tuning com o número na mão.

Por ora é o único item novo de obrigatoriedade vindo da trilha de conhecimento; os demais pontos da trilha ficam fora até decisão própria.

## Por quê

Sem o Langfuse implementado do mesmo jeito em todos os agentes, o registro do turno existe no banco mas não dá para abrir uma conversa, comparar versões e medir a tradução e a ligação por modelo, que é o que a Fase 5 do plano de gerenciamento da conversa precisa. Os agentes atuais do Matheus já enviam traces `turno` com spans `extrator` e `narrador` ao Langfuse Cloud; a decisão padroniza isso.

## Fonte

Skill `mp-langfuse-ops` da trilha de conhecimento do Matheus; seção "Observabilidade na prática: LangSmith, Langfuse e OpenTelemetry" do `docs/FRAMEWORK.md`.

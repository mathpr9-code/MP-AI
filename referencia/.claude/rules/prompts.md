---
paths:
  - "prompts/**"
---

# Prompts dos papéis de modelo (extrator, redator, transcrição, visão)

- Antes de escrever ou mudar prompt, chamada ou parâmetro, leia o material do modelo do papel na página de Skills do
  Notion: Claude Haiku 5.5 (skill, extrator, redator, guia de engenharia da API da Anthropic, guia de RAG) ou Gemini
  3.5 Flash-Lite (skill, extrator, redator, guia de engenharia da API do Google, playbook da Vertex, guia de RAG). Em
  dúvida entre os dois, o comparativo de provedores. O que o material diz vence a memória do agente.
- Prompt muda só com rodada de medição antes e depois (`scripts/rodar_casos.py`), critério escrito antes e o custo
  estimado dito ao Matheus. A rodada fica em `docs/evals/rodadas/`; a escolha vira ADR.
- O extrator só traduz: schema da posição atual, uma tarefa por chamada, evidência literal da mensagem atual. Nada de
  posição, resposta, transferência, confiança ou julgamento no schema ou no texto do prompt.
- Erro de leitura se corrige primeiro na arquitetura (schema, catálogo, sinal, verificador), não acrescentando regra
  ao prompt.
- O redator recebe orientação (`Guidance`: aconteceu, precisa, opções, resposta base), nunca frase pronta. Exemplos
  do prompt são de empresas fictícias e de segmentos diferentes: ensinam o caminho, não a frase.
- O que foi exemplo de prompt sai do gold set de medição.

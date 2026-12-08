---
paths:
  - "prompts/**"
---

# Prompts dos papéis de modelo (extrator, redator, transcrição, visão)

- Antes de mudar prompt ou parâmetro, leia a skill do modelo do papel (por exemplo, a do Claude Haiku ou do GPT-5.4
  Mini).
- Prompt muda só com rodada de medição antes e depois (`scripts/rodar_casos.py`), critério escrito antes e o custo
  estimado dito ao Matheus. A rodada fica em `docs/evals/rodadas/`; a escolha vira ADR.
- O extrator só traduz: schema da posição atual, uma tarefa por chamada, evidência literal da mensagem atual. Nada de
  posição, resposta, transferência, confiança ou julgamento no schema ou no texto do prompt.
- Erro de leitura se corrige primeiro na arquitetura (schema, catálogo, sinal, verificador), não acrescentando regra
  ao prompt.
- O redator recebe orientação (`Guidance`: aconteceu, precisa, opções, resposta base), nunca frase pronta. Exemplos
  do prompt são de empresas fictícias e de segmentos diferentes: ensinam o caminho, não a frase.
- O que foi exemplo de prompt sai do gold set de medição.

# Dois modelos de texto: Claude Haiku 5.5 e Gemini 3.5 Flash-Lite

- **Data:** 09/12/2026
- **Quem decidiu:** Matheus Pereira Ribeiro
- **O que foi decidido:** os modelos de texto do framework (extrator, redator, verificador, juiz, leitura de imagem)
  são dois: o Claude Haiku 5.5 e o Gemini 3.5 Flash-Lite. Cada papel escolhe entre os dois na rodada medida, e o outro
  fica como candidato e como reserva. Saem do framework os modelos que não são usados: Haiku 4.5, Sonnet 5.5, a linha
  GPT (4.1 mini, 5.4 mini, 6 Luna, 6.1 Terra, 6.1 Sol), as outras faixas do Gemini (2.5, 3.6, 3.8), Grok, Qwen,
  DeepSeek e Kimi. A OpenAI sai dos modelos de texto e fica no RAG, nos embeddings. O RAG ganha o comparativo próprio
  de embeddings (OpenAI, Google, Voyage) e de rerankers (Cohere, Voyage, Vertex). Fine-tuning só no Gemini, pela
  Vertex AI. Nas palavras dele: "não faz sentido ter o Haiku 4.5 se a gente não utiliza ele. Também não faz sentido
  ter o Sonnet 5.5 se a gente não utiliza ele."
- **Por quê:** o framework listava treze modelos de sete provedores, a maioria nunca usada, e o canvas de cada
  projeto partia de uma lista que não refletia o que de fato se usa. Os dois modelos escolhidos têm material oficial
  completo nas skills do Notion e foram comparados lado a lado em 09/12/2026 (preço, Batch, cache, saída estruturada,
  retenção zero).
- **O que muda:** `docs/FRAMEWORK.md` ("Escolha de modelo por etapa" reescrita; novo "Modelos de embedding e
  reranker" em 3 Investigar; alavanca de raciocínio; reserva por papel; Azure e AWS; adaptação do modelo; perguntas
  em aberto; Fontes), `docs/modelos.md` reescrita, faixa "Modelos por papel" do canvas, `referencia/.claude/rules/
  prompts.md` e a página do Notion, no mesmo dia. Modelo fora da dupla só entra com nova decisão registrada aqui,
  skill no padrão e rodada.

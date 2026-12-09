# Temperatura sai do framework; saída é codificada para o destino

- **Data:** 09/12/2026
- **Quem decidiu:** Matheus Pereira Ribeiro
- **O que foi decidido:** o framework deixa de prescrever "temperatura baixa" para o extrator. Temperatura não é
  parâmetro de nenhum papel: na família Claude 5.x ela sai da requisição (valor fora do padrão dá 400) e na família
  Gemini 3.x fica no padrão 1,0. A estabilidade vem do schema fechado, do esforço de pensamento fixo por chamada, das
  faixas, do parser e do catálogo, e é medida em cinco passagens. A saída de modelo que vai para outro formato (página,
  relatório, banco) é codificada para o destino. Nas palavras dele: "eu tenho que mudar o framework de IA, para que o
  material original fique alinhado".
- **Por quê:** a revisão de 09/12/2026 do extrator da Lúcia contra as fontes (guias de migração da Anthropic para o
  Haiku 5.5 e o Sonnet 5.5, guias do Gemini 3, OWASP LLM05:2025 / LLM10:2026) mostrou que a prescrição antiga não vale
  nos modelos candidatos: no Claude dá erro, no Gemini piora o raciocínio, e pela OpenRouter é ignorada sem aviso.
- **O que muda:** `docs/FRAMEWORK.md` (Interpretar, fundamentos das fronteiras, parágrafo "Temperatura" da
  calibração, tabela de skills, Fontes), `docs/modelos.md` (restrições do Haiku 5.5 e do Sonnet 5.5) e a página do
  Notion, no mesmo dia.

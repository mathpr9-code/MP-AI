# Hospitalidade conversacional: piso de toda conversa, leitura do momento e gold set elevado

- **Data:** 15/12/2026
- **Quem decidiu:** Matheus Pereira Ribeiro
- **O que foi decidido:** a pesquisa "a anfitriã que conversa" (14/12/2026, página de Skills do Notion, feita para
  um agente de restaurante) vira parte do framework de IA, de forma universal:
  1. Seção nova "Hospitalidade conversacional — o piso de toda conversa", dentro de "Construção conversacional",
     ligada aos passos 0.6 e 0.8 da Etapa 0 e à regra 9 do bloco. Não é etapa do fluxo nem fase do ciclo.
  2. Três camadas: fatos e conduta (core), voz do cliente (`voz.yaml`), piso de hospitalidade (framework). A voz muda
     o registro; não baixa o piso.
  3. Leitura do momento (pressa, dúvida, irritação, celebração, satisfação, delicado, neutro): lida pelo extrator com
     evidência literal, somada a sinais em código; o código escolhe o ajuste e entrega ao redator.
  4. Gold set elevado: quando o cliente não tem goal set nem conversas boas, as conversas que existem são reescritas
     pelo piso, marcadas como simuladas, passam pelos portões em código e, aprovadas, viram o gold set v0 e os
     exemplos do redator.
  5. A rubrica de naturalidade passa de 6 para 12 critérios, com 5 portões eliminatórios e 10 regras de forma
     checadas por código; o emoji vira parâmetro do `voz.yaml`.
  6. Tratamento padrão, quando o cliente não decidir: "você" em registro formal, sem "te"; passa a "o senhor / a
     senhora" quando o cliente usar esse registro.
  7. Skill `hospitalidade-conversacional` no modelo de projeto (`referencia/.claude/skills/`) e na página de Skills do
     Notion; a página da pesquisa fica fixa, como fonte. A mesma skill serve ao Framework Chatbot.

  Nas palavras dele: "não é que toda IA vai ser uma anfitriã, mas uma anfitriã sabe se comportar e falar com o
  cliente"; "a gente consegue construir boas interações com o material dele a partir de uma boa skill de como ensinar
  a IA a falar. E aí, aquilo vira o goal set do cliente."
- **Por quê:** o framework tinha voz por cliente e rubrica, mas nada que garantisse o nível de acolhimento quando o
  cliente não traz material bom, e só uma linha genérica sobre "adequação ao momento". A pesquisa traz base primária
  (Google Conversation Design, NN/g, WhatsApp Business Policy, Lei 15.263/2025, Go e Sundar 2019, Hu et al. 2018,
  Crolic et al. 2022, Glikson et al. 2018) para escuta, resposta primeiro, tom, leitura do sentimento e forma no
  WhatsApp.
- **Modelo:** a leitura do momento e a anotação das conversas usam os dois modelos de texto da decisão de 09/12
  (Claude Haiku 5.5 e Gemini 3.5 Flash-Lite), medidos antes, como toda peça.
- **O que muda:** `docs/FRAMEWORK.md` (seção nova, dez etapas, abertura, guia de voz, rubrica, contrato do extrator,
  passos 0.6 e 0.8, regra 9, skills, Fontes), partes geradas, `referencia/AGENTS.md` (regra 9), skill nova em
  `referencia/.claude/skills/`, a página do framework e a página de Skills no Notion, no mesmo dia.

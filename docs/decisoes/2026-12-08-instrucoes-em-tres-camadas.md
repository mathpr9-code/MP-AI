# Instruções do agente de código em três camadas

- **Data:** 08/12/2026
- **Quem decidiu:** Matheus Pereira Ribeiro
- **O que foi decidido:** o framework adota a organização das instruções do Framework Chatbot (seção 15.1): AGENTS.md
  como fonte única das regras de toda sessão, importado pelo CLAUDE.md; regras por caminho em `.claude/rules/`; plano,
  decisões, histórico e pendências em `docs/`. Vale para os projetos novos (Etapa 0, prompt de partida e regra).
  Este repositório segue a mesma organização. O material de migração dos projetos que já existem é à parte: não
  entra no framework nem no GitHub.
- **Por quê:** em projetos reais o CLAUDE.md passou de 2.000 linhas, misturando plano, decisões, histórico e regras, e
  o agente de código perdeu o foco e saiu do plano. A recomendação da Anthropic é menos de 200 linhas por arquivo.
- **O que muda:** plano `docs/plans/2026-12-08-instrucoes-em-tres-camadas.md`.

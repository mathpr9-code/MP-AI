# Instruções do agente de código em três camadas

- **Data:** 08/12/2026
- **Quem decidiu:** Matheus Pereira Ribeiro
- **O que foi decidido:** as instruções do agente de código ficam em três camadas: AGENTS.md (fonte única, regras de
  toda sessão e mapa) importado pelo CLAUDE.md; regras por caminho em `.claude/rules/`; plano, decisões, histórico e
  pendências em `docs/`. O que carrega sempre soma até 200 linhas.
- **Por quê:** CLAUDE.md com mais de 2.000 linhas, misturando plano, decisões, histórico e regras, fez o agente sair
  do plano. A documentação de memória do Claude Code recomenda menos de 200 linhas e regras por caminho.
- **O que muda:** `AGENTS.md`, `CLAUDE.md`, `.claude/rules/`, `docs/plans/`, `docs/decisoes/`, `docs/historico.md`,
  `docs/pendencias.md`; a T4 passa a conferir as três camadas.

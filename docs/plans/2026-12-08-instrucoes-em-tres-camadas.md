# Instruções do agente de código em três camadas

Aprovado por Matheus Pereira Ribeiro em 08/12/2026 (pedido: organizar o framework como foi organizado o Framework
Chatbot, seção 15.1, para que os projetos novos sigam a estrutura).

## Material 1 — o framework

1. Seção "Organização das instruções — passo 0.5" no Notion e no `docs/FRAMEWORK.md`: o problema, o que a
   documentação de memória do Claude Code diz, as três camadas, as proteções e o que a T4 confere.
2. Bloco "Regras do framework — uma por etapa" passa a morar no AGENTS.md do projeto, com a regra 17 (três camadas).
3. Etapa 0: passos 0.3 e 0.5, entregáveis, árvore do repositório, tabela de arquivos, travas T2 e T4, gate e prompt
   de partida (regra de prioridade).
4. Modelos em `referencia/`: AGENTS.md, CLAUDE.md, `.claude/rules/`, `docs/plans/`, `docs/decisoes/`,
   `docs/historico.md`, `docs/pendencias.md`, `plano` e `sempre_editaveis` no plano ativo, hook de início de sessão,
   `scripts/conferir_instrucoes.py` com testes.

## Material 2 — a migração

5. O material de migração de projetos que já têm um CLAUDE.md grande é à parte: não entra no framework nem no
   GitHub (decisão do Matheus em 08/12/2026).

## Este repositório

6. AGENTS.md com as regras do repositório e o mapa; CLAUDE.md com `@AGENTS.md`; `.claude/rules/` por caminho
   (framework, referência, quadros); `docs/plans/`, `docs/decisoes/`, `docs/historico.md`, `docs/pendencias.md`.
7. O bloco de regras que estava no CLAUDE.md deste repositório vai para `referencia/AGENTS.md`, o modelo.
8. README (estrutura) atualizado; pytest da referência verde; releitura do framework; um commit.

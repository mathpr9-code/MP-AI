# Plano da implementação de referência

Aprovado por Matheus Pereira Ribeiro.

## ref-01 — Máquina de estados, faixas e fronteiras (aprovado em 04/12/2026)

- Arquivos: `src/mp_agent/`, `tests/`, `config/faixas.yaml`, `docs/plano-ativo.json`, `README.md`.
- Critério: pytest verde; `test_arquitetura` verde; prova de bloqueio dos hooks demonstrada.

## ref-02 — Instruções em três camadas (aprovado em 08/12/2026)

- Arquivos: `AGENTS.md`, `CLAUDE.md`, `.claude/`, `docs/`, `scripts/conferir_instrucoes.py`,
  `tests/test_arquitetura.py`, `README.md`.
- Critério: `python scripts/conferir_instrucoes.py` sem problema; pytest verde; a prova de bloqueio cobre AGENTS.md,
  `.claude/rules/`, o plano citado e os arquivos de `sempre_editaveis`.

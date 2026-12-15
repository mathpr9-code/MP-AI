---
paths:
  - "referencia/**"
---

# Implementação de referência e modelo de projeto

- `referencia/` é o que o projeto copia no passo 0.5: AGENTS.md, CLAUDE.md, `.claude/` (settings, hooks, rules, skills),
  `docs/plano-ativo.json`, `docs/plans/`, `docs/decisoes/`, `docs/historico.md`, `docs/pendencias.md`,
  `scripts/conferir_instrucoes.py`, `scripts/pre-commit`.
- Antes de publicar: dentro de `referencia/`, `python -m pytest -q`, `bash .claude/hooks/prova.sh` e
  `python scripts/conferir_instrucoes.py`. A contagem de testes do README da referência acompanha a saída do pytest.
- Trava nova nasce com caso na prova de bloqueio (`.claude/hooks/prova.sh`).
- Regra do bloco do `referencia/AGENTS.md` muda junto com o bloco do `docs/FRAMEWORK.md`.

# Plano da referência — dados, auditoria, árvore e mudança de plano

Aprovado por Matheus Pereira Ribeiro em 30/12/2026. É a Fase 3 do plano do framework
`docs/plans/2026-12-30-base-documentada-dados-auditoria-e-arvore.md` (repositório MP-AI). O plano anterior,
`2026-12-04-referencia.md`, continua como registro dos passos ref-01 a ref-03, já concluídos.

## ref-04 — Falta só o atributo pedido: aviso e equipe (correção)

- Arquivos: `src/mp_agent/conversa.py`, `tests/error_suite/`, `README.md`, `docs/`.
- Critério: caso ERR-0047 vermelho antes e verde depois; suíte de erros e casos CONV verdes.

## ref-05 — Modelo de dados, qualidade, registro de rodada, auditoria, árvore e mudança de plano

- Arquivos: `db/`, `src/mp_agent/`, `scripts/`, `tests/`, `.claude/`, `docs/`, `requirements.txt`, `pyproject.toml`,
  `.gitignore`, `README.md`, `AGENTS.md`.
- Critério: `python scripts/auditar.py` aprovado num ambiente com o `requirements.txt` instalado; teste de alcance e
  de qualidade vermelhos antes e verdes depois; prova de bloqueio cobre o registro de auditoria.

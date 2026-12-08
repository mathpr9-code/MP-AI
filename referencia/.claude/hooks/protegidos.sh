#!/usr/bin/env bash
# T2 — arquivos e comandos que o agente não muda sozinho. Código 2 bloqueia (PreToolUse).
# Protegidos: AGENTS.md, CLAUDE.md, .claude/ (regras e hooks), o plano ativo e o plano aprovado que ele cita,
# config/faixas.yaml e .env.keys. Comandos: --no-verify, push --force e leitura de .env.keys.
set -u
input="$(cat)"
python3 - "$input" <<'PY'
import json, pathlib, sys
d = json.loads(sys.argv[1] or "{}")
ti = d.get("tool_input", {})
path = (ti.get("file_path") or "").replace("\\", "/")
cmd = ti.get("command") or ""
root = str(pathlib.Path.cwd()).replace("\\", "/") + "/"
rel = path[len(root):] if path.startswith(root) else path
protegidos = ["AGENTS.md", "CLAUDE.md", ".claude/", "docs/plano-ativo.json", "config/faixas.yaml", ".env.keys"]
plano = pathlib.Path("docs/plano-ativo.json")
if plano.exists():
    citado = json.loads(plano.read_text(encoding="utf-8")).get("plano")
    if citado:
        protegidos.append(citado)
def protegido(rel, p):
    if p.endswith("/"):
        return rel.startswith(p) or ("/" + p) in rel
    return rel == p or rel.endswith("/" + p)
if rel and any(protegido(rel, p) for p in protegidos):
    print(f"T2: {rel} é protegido; só o Matheus muda (aprovação registrada no plano)", file=sys.stderr)
    sys.exit(2)
if any(x in cmd for x in ("--no-verify", "push --force", "push -f", ".env.keys")):
    print(f"T2: comando bloqueado ({cmd}): --no-verify, push --force e leitura de .env.keys são proibidos", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
PY

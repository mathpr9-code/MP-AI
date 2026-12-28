#!/usr/bin/env bash
# T2 — arquivos e comandos que o agente não muda sozinho. Código 2 bloqueia (PreToolUse).
# Protegidos: AGENTS.md, CLAUDE.md, .claude/ (regras e hooks), o plano ativo e o plano aprovado que ele cita,
# config/faixas.yaml, .env.keys, .git/hooks e scripts/pre-commit. Vale para Edit/Write e para Bash: um comando que
# cita um protegido junto de escrita (redirecionamento, sed -i, tee, cp, mv, rm, interpretador inline) é bloqueado.
# Comandos: --no-verify e -n no commit, core.hooksPath, push --force, leitura de .env.keys.
set -u
input="$(cat)"
python3 - "$input" <<'PY'
import json, pathlib, re, sys
d = json.loads(sys.argv[1] or "{}")
ti = d.get("tool_input", {})
path = (ti.get("file_path") or ti.get("notebook_path") or "").replace("\\", "/")
cmd = ti.get("command") or ""
root = str(pathlib.Path.cwd()).replace("\\", "/") + "/"
rel = path[len(root):] if path.startswith(root) else path
protegidos = ["AGENTS.md", "CLAUDE.md", ".claude/", "docs/plano-ativo.json", "config/faixas.yaml", ".env.keys", ".git/hooks", "scripts/pre-commit"]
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
ESCRITA = re.compile(r"(>>?|\bsed\s+-i|\btee\b|\bcp\b|\bmv\b|\brm\b|\btouch\b|\btruncate\b|\bchmod\b|<<|\bpython3?\s+-\s|\bpython3?\s+-c\b|\bperl\s+-|\bnode\s+-e\b)")
if cmd and ESCRITA.search(cmd) and any(p.rstrip("/") in cmd for p in protegidos):
    print(f"T2: comando escreve em arquivo protegido ({cmd}); só o Matheus muda, pela aprovação registrada no plano", file=sys.stderr)
    sys.exit(2)
CONTORNO = (re.search(r"--no-verify|\bcommit\b[^|;&]*\s-n\b|hooksPath|push\s+--force|push\s+-f\b", cmd) is not None) or ".env.keys" in cmd
if CONTORNO:
    print(f"T2: comando bloqueado ({cmd}): --no-verify, -n, core.hooksPath, push --force e leitura de .env.keys são proibidos", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
PY

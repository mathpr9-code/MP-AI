#!/usr/bin/env bash
# T1/T2 — edição só nos arquivos permitidos do passo ativo de docs/plano-ativo.json, ou nos sempre_editaveis
# (decisões, histórico, pendências, handoff), que o agente registra a qualquer momento. Código 2 bloqueia.
set -u
input="$(cat)"
python3 - "$input" <<'PY'
import json, sys, pathlib
d = json.loads(sys.argv[1]); path = d.get("tool_input", {}).get("file_path", "")
if not path:
    sys.exit(0)
plano = json.loads(pathlib.Path("docs/plano-ativo.json").read_text(encoding="utf-8"))
ativo = next(p for p in plano["passos"] if p["id"] == plano["passo_ativo"])
rel = path.replace("\\", "/")
root = str(pathlib.Path.cwd()).replace("\\", "/") + "/"
if rel.startswith(root):
    rel = rel[len(root):]
permitidos = ativo["arquivos_permitidos"] + plano.get("sempre_editaveis", [])
if not any(rel.startswith(a) for a in permitidos):
    print(f"T1: {rel} não está nos arquivos permitidos do passo {ativo['id']}; peça aprovação", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
PY

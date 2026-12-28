#!/usr/bin/env bash
# T1/T2 — edição só nos arquivos permitidos do passo ativo de docs/plano-ativo.json, ou nos sempre_editaveis
# (decisões, histórico, pendências, handoff), que o agente registra sem passo novo. Nada passa, nem os registros,
# sem o autorizo do Matheus no passo ativo. Código 2 bloqueia.
# Vale para Edit, Write, MultiEdit, NotebookEdit e também para Bash: um comando que escreve em arquivo
# (redirecionamento, sed -i, tee, cp, mv, rm, touch, interpretador inline, heredoc) passa pela mesma lista.
# O passo ativo só libera edição com o "autorizo" do Matheus registrado no campo autorizacao do passo.
# PLANO_ATIVO (variável de ambiente) troca o arquivo do plano, só para a prova de bloqueio.
set -u
input="$(cat)"
python3 - "$input" <<'PY'
import json, os, pathlib, re, sys
d = json.loads(sys.argv[1] or "{}")
ti = d.get("tool_input", {})
path = (ti.get("file_path") or ti.get("notebook_path") or "").replace("\\", "/")
cmd = ti.get("command") or ""
root = str(pathlib.Path.cwd()).replace("\\", "/") + "/"

ESCRITA = re.compile(r"(>>?|\bsed\s+-i|\btee\b|\bcp\b|\bmv\b|\brm\b|\btouch\b|\btruncate\b|\bmkdir\b|<<|\bpython3?\s+-\s|\bpython3?\s+-c\b|\bperl\s+-|\bnode\s+-e\b|\bruby\s+-e\b)")
CAMINHO = re.compile(r"(?<![\w@])((?:\.{1,2}/|/)?(?:[\w.-]+/)*[\w.-]+\.[A-Za-z0-9]{1,6}|(?:[\w.-]+/)+[\w.-]*)")
IGNORAR = {"python3", "python", "bash", "pytest", "ruff", "bandit", "git"}

def rel_de(p):
    p = p.replace("\\", "/")
    return p[len(root):] if p.startswith(root) else p.lstrip("./") if p.startswith("./") else p

plano_path = pathlib.Path(os.environ.get("PLANO_ATIVO", "docs/plano-ativo.json"))
plano = json.loads(plano_path.read_text(encoding="utf-8"))
ativo = next(p for p in plano["passos"] if p["id"] == plano["passo_ativo"])
permitidos = ativo["arquivos_permitidos"] + plano.get("sempre_editaveis", [])

def permitido(rel):
    return any(rel.startswith(a) for a in permitidos)

alvos = []
if path:
    alvos.append(rel_de(path))
elif cmd and ESCRITA.search(cmd):
    for m in CAMINHO.finditer(cmd):
        tok = m.group(1)
        if tok in IGNORAR or tok.startswith("-") or re.fullmatch(r"\d+(\.\d+)*", tok):
            continue
        alvos.append(rel_de(tok))
if not alvos:
    sys.exit(0)

aut = (ativo.get("autorizacao") or {}).get("texto", "").strip().lower()
if aut != "autorizo":
    print(f"T1: passo {ativo['id']} sem o 'autorizo' do Matheus no campo autorizacao; nenhuma edição antes disso", file=sys.stderr)
    sys.exit(2)
fora = [a for a in alvos if not permitido(a)]
if fora:
    como = "comando" if cmd else "edição"
    print(f"T1: {', '.join(fora)} não está nos arquivos permitidos do passo {ativo['id']} ({como}); peça aprovação", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
PY

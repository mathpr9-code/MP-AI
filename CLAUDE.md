# CLAUDE.md — MP-AI

Regras para qualquer agente de código que trabalhe neste repositório.

## Commits — regra obrigatória

Todo commit deste repositório sai com a identidade do Matheus:
- autor e committer: Matheus Pereira Ribeiro <247633548+mathpr9-code@users.noreply.github.com>
- antes do primeiro commit da sessão, conferir com git config user.name e git config user.email;
  se estiver diferente, configurar no repositório com git config user.name e git config user.email
- a linha de co-autoria do agente (Co-Authored-By) se mantém; sem link de sessão e sem
  assinatura de ferramenta na mensagem de commit nem na descrição de PR;
- mensagem de commit em português, dizendo o que mudou e por quê.

## Como editar o framework

- Toda mudança termina com a releitura do `docs/FRAMEWORK.md` inteiro (regra 7 de "Como usar este documento"): contagens, nomes, quadros, fluxo, contratos, casos SEC e TUR, READMEs de bloco e este README. O que ficou incoerente é corrigido no mesmo commit.

- A fonte de verdade é a página do Notion, exportada para `docs/FRAMEWORK.md`. Depois de exportar, rodar `python scripts/dividir_framework.py`; não editar `docs/partes/` à mão.
- Os quadros são gerados por `scripts/diagramas/` (`canvas_agente.py`, `fluxo_agente.py`); diagrama é sempre `.excalidraw.json`, PNG só como prévia.
- Antes de publicar mudança em `referencia/`, rodar `pytest` dentro de `referencia/`.

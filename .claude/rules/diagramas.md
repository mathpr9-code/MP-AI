---
paths:
  - "scripts/diagramas/**"
  - "docs/architecture/diagrams/**"
---

# Quadros

- Os quadros saem de `scripts/diagramas/` (`canvas_agente.py`, `fluxo_agente.py`, `quadro.py`); não editar o
  `.excalidraw.json` à mão sem levar a mudança para o gerador.
- Prévia PNG: `rsvg-convert -z 1.5` no canvas e `-z 1.2` no fluxo.
- Mudança no quadro que muda uma regra ou uma peça muda também o `docs/FRAMEWORK.md` e o README de bloco.

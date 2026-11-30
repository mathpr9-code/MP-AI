"""Gerador mínimo de quadros: o mesmo desenho sai como .excalidraw.json (fonte) e .svg (prévia).

Fonte de verdade é sempre o .excalidraw.json. O SVG só existe para gerar a prévia PNG
que aparece no GitHub (rsvg-convert).
"""
from __future__ import annotations

import json
import random
from html import escape

CHAR_W = 0.53  # largura média de caractere da Helvetica, em fração do tamanho da fonte
LINE_H = 1.25


def text_width(line: str, size: float) -> float:
    return len(line) * size * CHAR_W


def wrap(text: str, max_w: float, size: float) -> str:
    """Quebra cada parágrafo por palavras para caber em max_w."""
    out = []
    for para in text.split("\n"):
        line = ""
        for word in para.split(" "):
            cand = f"{line} {word}".strip()
            if line and text_width(cand, size) > max_w:
                out.append(line)
                line = word
            else:
                line = cand
        out.append(line)
    return "\n".join(out)


class Board:
    def __init__(self, seed: int = 7):
        self.els: list[dict] = []
        self.svg: list[str] = []
        self.rng = random.Random(seed)
        self.n = 0
        self.colors: set[str] = set()

    # ---------- base ----------
    def _id(self, kind: str) -> str:
        self.n += 1
        return f"{kind}-{self.n:04d}"

    def _base(self, kind: str, x, y, w, h, stroke, bg, sw=1, dashed=False, round_=True) -> dict:
        return {
            "id": self._id(kind[:3]), "type": kind, "x": x, "y": y, "width": w, "height": h,
            "angle": 0, "strokeColor": stroke, "backgroundColor": bg, "fillStyle": "solid",
            "strokeWidth": sw, "strokeStyle": "dashed" if dashed else "solid", "roughness": 0,
            "opacity": 100, "groupIds": [], "frameId": None,
            "roundness": {"type": 3} if round_ else None,
            "seed": self.rng.randint(1, 2**31 - 1), "version": 1,
            "versionNonce": self.rng.randint(1, 2**31 - 1), "isDeleted": False,
            "boundElements": None, "updated": 1, "link": None, "locked": False,
        }

    # ---------- primitivas ----------
    def rect(self, x, y, w, h, stroke="#1e293b", bg="#ffffff", sw=1, dashed=False, radius=10, link=None):
        el = self._base("rectangle", x, y, w, h, stroke, bg, sw, dashed, radius > 0)
        el["link"] = link
        self.els.append(el)
        dash = ' stroke-dasharray="7 5"' if dashed else ""
        fill = "none" if bg == "transparent" else bg
        self.svg.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"{dash}/>'
        )

    def text(self, x, y, txt, size=13, color="#1e293b", align="left", bold=False, max_w=None):
        if max_w:
            txt = wrap(txt, max_w, size)
        lines = txt.split("\n")
        w = max(text_width(l, size) for l in lines)
        h = len(lines) * size * LINE_H
        ex = x if align == "left" else (x - w / 2 if align == "center" else x - w)
        el = self._base("text", ex, y, w, h, color, "transparent", round_=False)
        el.update({
            "text": txt, "originalText": txt, "fontSize": size, "fontFamily": 2,
            "textAlign": align, "verticalAlign": "top", "containerId": None,
            "lineHeight": LINE_H, "autoResize": True,
        })
        self.els.append(el)
        anchor = {"left": "start", "center": "middle", "right": "end"}[align]
        weight = ' font-weight="bold"' if bold else ""
        spans = "".join(
            f'<tspan x="{x}" dy="{size * LINE_H if i else size}">{escape(l)}</tspan>'
            for i, l in enumerate(lines)
        )
        self.svg.append(
            f'<text x="{x}" y="{y}" font-family="Helvetica, Arial, sans-serif" font-size="{size}" '
            f'fill="{color}" text-anchor="{anchor}"{weight}>{spans}</text>'
        )
        return h

    def arrow(self, pts, color="#334155", sw=2, dashed=False, head=True):
        x0, y0 = pts[0]
        rel = [[px - x0, py - y0] for px, py in pts]
        xs = [p[0] for p in rel]
        ys = [p[1] for p in rel]
        el = self._base("arrow", x0, y0, max(xs) - min(xs), max(ys) - min(ys), color, "transparent", sw, dashed)
        el.update({
            "roundness": None, "points": rel, "lastCommittedPoint": None,
            "startBinding": None, "endBinding": None, "startArrowhead": None,
            "endArrowhead": "arrow" if head else None, "elbowed": False,
        })
        self.els.append(el)
        d = " ".join(f"{'M' if i == 0 else 'L'}{px},{py}" for i, (px, py) in enumerate(pts))
        dash = ' stroke-dasharray="7 5"' if dashed else ""
        mid = "h" + color.lstrip("#")
        self.colors.add(color)
        mk = f' marker-end="url(#{mid})"' if head else ""
        self.svg.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"{dash}{mk}/>')

    # ---------- saída ----------
    def save(self, json_path: str, svg_path: str):
        doc = {
            "type": "excalidraw", "version": 2, "source": "https://github.com/mathpr9-code/MP-AI",
            "elements": self.els,
            "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None}, "files": {},
        }
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=1)
        def right(e):
            return e["x"] + max(p[0] for p in e["points"]) if e["type"] == "arrow" else e["x"] + e["width"]

        def bottom(e):
            return e["y"] + max(p[1] for p in e["points"]) if e["type"] == "arrow" else e["y"] + e["height"]

        W = max(right(e) for e in self.els) + 40
        H = max(bottom(e) for e in self.els) + 40
        head = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" '
            f'viewBox="0 0 {W:.0f} {H:.0f}"><defs>'
            + "".join(
                f'<marker id="h{c.lstrip("#")}" markerWidth="10" markerHeight="10" refX="9" refY="5" '
                f'orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
                for c in sorted(self.colors)
            )
            + '</defs>'
            f'<rect width="100%" height="100%" fill="#ffffff"/>'
        )
        with open(svg_path, "w", encoding="utf-8") as f:
            f.write(head + "".join(self.svg) + "</svg>")

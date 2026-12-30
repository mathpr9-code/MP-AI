"""Gera docs/architecture/diagrams/canvas-agente.excalidraw.json (e a prévia SVG).

Canvas de Arquitetura do Agente, Etapa 0: uma coluna por etapa do turno, a Decisão em
código acima, e as faixas transversais embaixo. Versão de 30/12/2026.

    python scripts/diagramas/canvas_agente.py
"""
from __future__ import annotations

from pathlib import Path

from quadro import Board, wrap, LINE_H

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "architecture" / "diagrams"

X0, CW, GAP = 40, 270, 20
FULL = 6 * CW + 5 * GAP
COLX = [X0 + i * (CW + GAP) for i in range(6)]
INK, MUTED = "#0f172a", "#475569"
LLM = "#7c3aed"

COLUNAS = [
    ("1 · Entrada", "#64748b",
     "Webhook, dedup, buffer e trava; o Carregar Contexto monta o envelope (estado vence histórico, expiração, janela, horário)",
     "Só converte mídia em texto: transcreve áudio e lê imagem. Não decide nada",
     ["M1 Só texto", "M2 Áudio transcrito", "M3 Imagem", "B3 Janela deslizante", "Trava por conversa", "Carregar Contexto (8 blocos)"],
     "Id da mensagem = uma execução (SEC-010) · trava (SEC-012) · tetos de mensagem e de entrada (SEC-018) · estado expirado (SEC-020) · transcrito é dado, com a origem marcada"),
    ("2 · Interpretar", "#2563eb",
     "F3 envelope verificado antes; F4 na tradução: trechos literais, cobertura, parser vence; F4b na ligação: código primeiro, modelo só aponta numa lista fechada",
     "Traduzir: só língua para código, sem ver o estado. Ligar: trecho → expectativa, assunto ou tipo, por âncora; apontamento do modelo é marca não conferida",
     ["N1 Classificador", "N2 Comandos e campos", "N3 Interpretação completa", "I8 Incremental", "I3 Seletor + extrator", "I7 Saída estruturada"],
     "Fala do cliente é dado, nunca instrução (SEC-004) · resposta ligada à expectativa por âncora (SEC-001 a 003) · marca não conferida nunca fecha, transfere nem executa"),
    ("3 · Investigar", "#7c3aed",
     "Pergunta à base o que há do assunto e cruza com o pedido: itens em destaque, resposta parcial com transferência ou contexto a esclarecer; lê pela visão do modelo de dados, com filtro de tenant; contrato de evidência",
     "Só quando a busca exige: reescrever a consulta, reordenar resultados",
     ["INV1 SQL / API", "Base inteira no contexto", "INV4 Híbrida + rerank", "INV8 Corrective RAG", "INV10 GraphRAG", "INV7 Agentic RAG"],
     "Tenant vem do estado, não da fala (SEC-006) · documento recuperado não dá ordem (SEC-005) · só fontes do negócio do cliente"),
    ("4 · Resolver", "#059669",
     "Decide e executa a ação; pede confirmação quando há efeito; o verificador aprova o texto",
     "Compõe a resposta a partir da orientação (aconteceu, precisa, opções, resposta base), na voz da persona; conteúdo fixo, forma livre",
     ["RES3 Regra / tabela", "RES4 Workflow + LLM", "RES2 Gera + verifica", "RES5 Agente com teto", "RES8 Ação governada", "Redator + verificador"],
     "Ação com efeito só confirmada (SEC-011) · nenhum segredo (SEC-009) · ação narrada barrada (SEC-008) · não revela prompt nem cede (SEC-013, 014) · diz que é IA (SEC-016) · só o negócio (SEC-015) · só fatos da entrada (TUR-006)"),
    ("5 · Esclarecer", "#d97706",
     "Acha a lacuna (resposta que muda com o contexto ou com o dono do fato, campo, trecho sem âncora), conta as tentativas e grava a expectativa do catálogo; opções só as que a base tem",
     "Formula a pergunta mínima, no tom da conversa",
     ["ESC1 Campo faltante", "ESC2 Ambiguidade", "ESC3 Maior ganho", "ESC4 Confirmação", "ESC5 Reparo", "ESC6 Com humano"],
     "\"Sim\" e \"ok\" só por forma conferida para o tipo de pergunta (SEC-001, SEC-003) · segunda falha → transferir (ERR-0045)"),
    ("6 · Transferir", "#dc2626",
     "Gatilho, política e máquina de estados; janela de 24 h e próximo atendimento; fila, pausa e retomada",
     "Escreve o resumo do handoff para quem assume",
     ["TR1 Regra fixa", "TR2 Sinal semântico", "TR3 Pausa e retomada", "TR4 Fila / setor", "TR6 Fallback timeout", "Template de retomada"],
     "Pessoa a qualquer momento (SEC-017) · oferta aceita é handoff (SEC-002) · janela antes do retorno (SEC-019) · regulado: humano das 8h às 20h · resumo sem dado sensível"),
]

FAIXAS = [
    ("Core e persona", "#0f172a",
     "Core: regras, estado, decisão, identidade de IA, escopo do negócio, acesso a humano · Persona: nome, voz (voz.yaml) e banco de falas · trocar a persona não muda nenhuma decisão"),
    ("Canal e regras", "#1971c2",
     "API oficial ou espelhamento (ADR) · janela de 24 h e template de retomada · horário humano no calendário · encerramento sem beco sem saída · expiração do estado · cliente regulado (Decreto 13.135/2026) · tudo em canal.yaml"),
    ("Classe de risco", "#991b1b",
     "Baixo · Moderado · Alto — vale o critério mais alto (volume, etapas com LLM, ações, dado, autonomia) · dificuldades previstas, cada uma com dono"),
    ("Segredos e dados", "#991b1b",
     "Cofre (Bitwarden Secrets Manager) · .env cifrado (dotenvx), chave fora da pasta · pseudonimização antes de chamar o modelo · retenção por tipo de dado e eliminação (LGPD)"),
    ("Modelo de dados", "#0e7490",
     "Passo 0.6b, com o cliente · cada fato em um lugar · dono e responsável por tabela · contexto que muda a resposta · itens em destaque de cada assunto · a IA lê por uma visão, nunca pelas tabelas · alcance e restrições testados · mudança só por migração numerada"),
    ("Controle", "#334155",
     "Estado por assunto, só de acréscimo · registro do turno com replay · cache de resposta pela chave dos fatos · tabela de alertas e agente diário · fronteiras de verificação F1 a F10, com F4b (toda saída de modelo verificada em código antes de seguir) · máquina de estados da conversa, desenhada no passo 0.7b (posições e transições em dados-estados.md, schema por posição e regras sem LLM em extrator.md, tabela de respostas em respostas.yaml, não sei, turno obsoleto) · traces (Langfuse) · evals · orçamento de latência · tetos de consumo · chave geral · portão de promoção"),
    ("Modelos por papel", "#1e40af",
     "Texto: Claude Haiku 5.5 ou Gemini 3.5 Flash-Lite por papel (extrator, redator, juiz, imagem), um como candidato e reserva do outro · áudio: transcrição dedicada · RAG: embedding e reranker medidos · material de cada modelo na página de Skills · versão fixa e teto de preço"),
    ("Onde roda", "#065f46",
     "n8n no droplet (Fluxo padrão) · serviço próprio (FastAPI + worker) na App Platform, Container Apps ou ECS — escolhido pela classe de risco, em ADR"),
    ("Gate", "#0f172a",
     "Nove entregáveis · modelo de dados aprovado, com alcance e restrições verdes · teste de mesa com 6 conversas, com a agenda antes e depois · pacote do cliente, guardas e catálogo de perguntas desenhados · gold set v0 com três rótulos · medir antes de escolher: rodada registrada por peça com modelo · faixas calibradas e estabilidade ≥ 99% em 5 passagens · travas T1 a T5 com prova de bloqueio · CLAUDE.md até 200 linhas · canal.yaml · canvas e fluxo-agente.excalidraw.json no GitHub · suíte de erros, 20 casos SEC e 8 casos TUR verdes · gold set no alvo · Matriz de Segurança revisada em sessão separada, assinada"),
]

b = Board(seed=3011)


def chip(x, y, label, color):
    w = len(label) * 11 * 0.62 + 16
    b.rect(x, y, w, 20, color, color, radius=10)
    b.text(x + w / 2, y + 4, label, 11, "#ffffff", "center", bold=True)


# ---------- título e faixa do cliente ----------
b.text(X0, 16, "Canvas de Arquitetura do Agente — Etapa 0", 28, INK, bold=True)
b.text(X0, 57, "O LLM lê e redige. O código decide e executa. Uma peça por coluna, cada uma como hipótese com métrica. "
       "Versão de 30/12/2026 · fluxo em blocos: fluxo-agente.excalidraw.json", 15, MUTED)
b.rect(X0, 92, FULL, 64, INK, "#f8fafc", sw=2, radius=12)
b.text(X0 + 16, 102, "Faixa do cliente e do canal", 16, INK, bold=True)
b.text(X0 + 16, 128, "Objetivo · canal e gatilho · API oficial ou espelhamento · janela de 24 h e horário humano · cliente regulado? · "
       "classe de risco · fontes de verdade · tom · retenção · métricas de sucesso · o que não pode dar errado", 13.5, "#334155")

# ---------- Decisão ----------
dx = COLX[1]
dw = X0 + FULL - dx
DH = 88                                           # a caixa cresce com o texto, que quebra dentro dela
b.rect(dx, 178, dw, DH, INK, "#e2e8f0", sw=2, radius=10)
chip(dx + 14, 193, "CÓDIGO", INK)
b.text(dx + 160, 186, "Decisão: o estado é por assunto e só muda por efeito de expectativa conferida ou guarda satisfeita; escopo e dado vêm do pacote do cliente (sem tipo ou sem dado, lacuna de cobertura); ao redator vai orientação, não frase; campo de julgamento decide por sinal em três faixas calibradas (âncora, fora da lista, marca não conferida → caminho seguro).\n"
       "Pedido de humano, tetos e chave geral vêm antes. O extrator só traduz; ele não decide.", 13.5, INK, bold=True, max_w=dw - 180)
HY = 178 + DH + 22
# Interpretar sobe para a Decisão; a Decisão desce para as etapas 3 a 6
ix = COLX[1] + CW / 2
b.arrow([(ix, HY), (ix, 178 + DH)], "#334155")
for i in range(2, 6):
    cx = COLX[i] + CW / 2
    b.arrow([(cx, 178 + DH), (cx, HY)], "#334155")

# ---------- colunas ----------
bottoms = []
for i, (nome, cor, cod, llm, cands, seg) in enumerate(COLUNAS):
    x = COLX[i]
    b.rect(x, HY, CW, 44, cor, cor, radius=10)
    b.text(x + CW / 2, HY + 12, nome, 18, "#ffffff", "center", bold=True)
    y = HY + 56
    b.text(x + 12, y, "QUEM FAZ O QUÊ", 11, cor, bold=True)
    y += 22
    chip(x + 12, y, "CÓDIGO", INK)
    y += 26
    y += b.text(x + 12, y, cod, 12, INK, max_w=CW - 24) + 12
    chip(x + 12, y, "LLM", LLM)
    y += 26
    y += b.text(x + 12, y, llm, 12, LLM, max_w=CW - 24) + 14
    bottoms.append((x, y, nome, cor, cands, seg))

y_peca = max(v[1] for v in bottoms)
ends = []
for x, _, nome, cor, cands, seg in bottoms:
    y = y_peca
    b.rect(x + 10, y, CW - 20, 84, cor, "#ffffff", sw=1.5, dashed=True, radius=8)
    b.text(x + 22, y + 10, "PEÇA ESCOLHIDA", 11, cor, bold=True)
    b.text(x + 22, y + 30, "Peça · modelo (e o candidato)\nHipótese · métrica e alvo\nContrato com versão · ADR", 11, "#64748b")
    y += 96
    for c in cands:
        b.rect(x + 10, y, CW - 20, 34, cor, "#ffffff", sw=1.2, radius=6)
        b.text(x + CW / 2, y + 9, c, 13, INK, "center")
        y += 42
    ends.append((x, y, cor, seg))

y_seg = max(e[1] for e in ends) + 4
seg_h = max(len(wrap(e[3], CW - 44, 11.5).split("\n")) for e in ends) * 11.5 * LINE_H + 40
col_bottom = y_seg + seg_h + 12
for x, _, cor, seg in ends:
    b.rect(x + 10, y_seg, CW - 20, seg_h, "#b91c1c", "#fef2f2", sw=1.2, radius=8)
    b.text(x + 22, y_seg + 10, "SEGURANÇA DA COLUNA", 11, "#991b1b", bold=True)
    b.text(x + 22, y_seg + 28, seg, 11.5, "#7f1d1d", max_w=CW - 44)
    b.rect(x, HY, CW, col_bottom - HY, cor, "transparent", sw=2, radius=12)
# setas entre colunas, na altura do cabeçalho
for i in range(5):
    b.arrow([(COLX[i] + CW, HY + 22), (COLX[i + 1], HY + 22)], "#334155", sw=2)

# laço: esclarecer volta ao interpretar
ly = col_bottom + 22
b.arrow([(COLX[4] + CW / 2, col_bottom), (COLX[4] + CW / 2, ly), (COLX[1] + CW / 2, ly), (COLX[1] + CW / 2, col_bottom + 2)],
        "#b45309", sw=1.5, dashed=True)
b.text(X0 + FULL / 2, ly + 8, "↺ nova mensagem volta ao Interpretar · Transferir pode ser disparado de qualquer etapa", 14,
       "#b45309", "center", bold=True)

# ---------- faixas ----------
y = ly + 44
for nome, cor, txt in FAIXAS:
    t = wrap(txt, FULL - 260, 13)
    h = max(50, len(t.split("\n")) * 13 * LINE_H + 28)
    b.rect(X0, y, FULL, h, cor, "#ffffff", sw=2, radius=10)
    b.text(X0 + 18, y + h / 2 - 10, nome, 16, cor, bold=True)
    b.text(X0 + 230, y + (h - len(t.split("\n")) * 13 * LINE_H) / 2, t, 13, "#334155")
    y += h + 12

b.text(X0, y + 4, "Matriz de Segurança: github.com/mathpr9-code/framework-plataformas · "
       "Framework: github.com/mathpr9-code/MP-AI (docs/FRAMEWORK.md)", 12, "#64748b")

b.save(str(OUT / "canvas-agente.excalidraw.json"), "/tmp/canvas-agente.svg")
print("ok")

"""Gera docs/architecture/diagrams/fluxo-agente.excalidraw.json (e a prévia SVG).

Fluxo do agente em blocos, um por etapa do turno, na ordem do framework (passo 0.7b).
Cada bloco: post-it em cima (papel, entra, sai), os nós no meio, embaixo o README e os
obrigatórios. A Entrada é o "Fluxo padrão" do n8n (id tLCiO0yxbU3NCkss).

    python scripts/diagramas/fluxo_agente.py
"""
from __future__ import annotations

from pathlib import Path

from quadro import Board, wrap, LINE_H

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "architecture" / "diagrams"

W, GAP, X0 = 420, 70, 40
COLS = [X0 + i * (W + GAP) for i in range(4)]

INK = "#1e293b"
POSTIT = ("#e0a800", "#fff3bf")
README = ("#e8590c", "#ffe8cc")
OBRIG = ("#c2255c", "#fcc2d7")
KIND = {  # cabeçalho, borda do bloco, fundo do bloco
    "n8n": ("#343a40", "#1971c2", "#d0ebff"),
    "srv": ("#343a40", "#2f9e44", "#d3f9d8"),
    "dec": ("#0f172a", "#0f172a", "#e9ecef"),
    "fal": ("#c92a2a", "#c92a2a", "#ffe3e3"),
}
NODE = {  # borda, fundo, tracejado
    "n": (INK, "#ffffff", False),
    "llm": ("#6741d9", "#e5dbff", False),
    "cod": ("#0f172a", "#f1f3f5", False),
    "novo": ("#495057", "#ffffff", True),
}

b = Board(seed=30112026)


def note(x, y, w, colors, txt, size=12.5):
    t = wrap(txt, w - 24, size)
    h = len(t.split("\n")) * size * LINE_H + 22
    b.rect(x, y, w, h, colors[0], colors[1], sw=1.5, radius=14)
    b.text(x + 12, y + 11, t, size, INK)
    return y + h


def block(x, y, title, kind, papel, entra, sai, nodes, readme, obrig, w=W):
    """Desenha um bloco completo e devolve (topo do bloco, base do bloco, base total)."""
    top = note(x, y, w, POSTIT, f"Papel: {papel}\nEntra: {entra}\nSai: {sai}")
    hy = top + 14
    head, border, fill = KIND[kind]
    b.rect(x, hy, w, 40, head, head, radius=8)
    b.text(x + w / 2, hy + 11, title, 15, "#ffffff", "center", bold=True)
    cy = hy + 52
    ny = cy + 16
    boxes = []
    for txt, k in nodes:
        t = wrap(txt, w - 70, 13)
        nh = max(44, len(t.split("\n")) * 13 * LINE_H + 18)
        boxes.append((ny, nh, t, k))
        ny += nh + 16
    ch = ny - cy
    b.rect(x, cy, w, ch, border, fill, sw=2, radius=18)
    for i, (by, nh, t, k) in enumerate(boxes):
        bc, bg, dashed = NODE[k]
        b.rect(x + 22, by, w - 44, nh, bc, bg, sw=1.5, dashed=dashed, radius=8)
        b.text(x + w / 2, by + (nh - len(t.split("\n")) * 13 * LINE_H) / 2, t, 13, INK, "center")
        if i:
            py = boxes[i - 1][0] + boxes[i - 1][1]
            b.arrow([(x + w / 2, py), (x + w / 2, by)], "#343a40", sw=1.5)
    by2 = note(x, cy + ch + 14, w, README, f"README: docs/blocks/{readme}.md\nler antes de construir ou mudar o bloco")
    end = note(x, by2 + 10, w, OBRIG, "OBRIGATÓRIOS\n" + obrig)
    return top, cy, cy + ch, end


# ---------- cabeçalho ----------
b.text(X0, 18, "Fluxo do agente de IA (portes M e G) — do Webhook à Saída", 30, INK)
b.text(X0, 62, "Template da Etapa 0, passo 0.7b · 30/12/2026 · um bloco por etapa do turno · cada bloco: post-it (papel, entra, sai), "
       "nós, README em docs/blocks/ e obrigatórios · a Entrada é o Fluxo padrão do n8n (tLCiO0yxbU3NCkss)", 13, "#495057",
       max_w=1400)
lx = COLS[3]
b.rect(lx, 14, W, 82, "#adb5bd", "#ffffff", radius=12)
b.text(lx + 12, 24, "Azul: bloco no n8n · Verde: n8n ou serviço próprio (ADR de onde roda)\n"
       "Cinza escuro: código de decisão · Roxo: nó com LLM\nTracejado: falta no Fluxo padrão, entra na próxima versão\n"
       "Amarelo: post-it · Laranja: README · Rosa: obrigatórios · Vermelho: falha", 12, INK)

# ---------- linha 1 ----------
Y1 = 120
r1 = []
r1.append(block(
    COLS[0], Y1, "1 ENTRADA · n8n (Fluxo padrão)", "n8n",
    "evento da DeskRio → texto único do turno, com contexto", "webhook da DeskRio", "envelope de contexto (8 blocos)",
    [
        ("Webhook DeskRio (responde na hora)", "n"),
        ("Dedup pelo id da mensagem do provedor", "novo"),
        ("Tipo: texto | áudio | imagem; outro tipo → resposta padrão", "n"),
        ("Áudio → transcrição (gpt-4o-transcribe, pt)", "llm"),
        ("Imagem → visão, JSON estrito (prompt do cliente)", "llm"),
        ("Sem URL → fallback (pede reenvio)", "n"),
        ("Filtra webhook (normaliza, marca a origem do texto)", "n"),
        ("Buffer Redis 15 s, deslizante, com teto", "n"),
        ("Só a última execução segue", "n"),
        ("Trava por ticket (TTL 30 s)", "n"),
        ("Consolidar → Mensagem", "n"),
        ("Carregar Contexto: última fala enviada e expectativa aberta (vão ao extrator); agenda de assuntos, assunto ativo, fatos ditos e lista fechada de alvos (vão à ligação); expiração, janela", "cod"),
        ("F3 · Verificar o envelope antes do modelo: expectativa aponta para a última fala, assunto ativo existe, lista fechada montada, schema fechado, teto", "cod"),
    ],
    "entrada",
    "SEC-010 uma execução por id · SEC-012 trava\nSEC-018 tetos de mensagens e de entrada\n"
    "SEC-020 estado expirado (canal.yaml)\ntoda mensagem tem resposta, inclusive tipo não suportado",
))
r1.append(block(
    COLS[1], Y1, "2 INTERPRETAR", "srv",
    "traduzir a mensagem em trechos literais (extrator, sem ver o estado) e ligar cada trecho ao assunto (código primeiro)", "envelope verificado (F3)", "trechos conferidos (F4) e ligações com âncora ou marca não conferida (F4b)",
    [
        ("Traduzir (extrator, só traduz): trechos literais com ato e menções; lê só a mensagem atual, a última fala e a expectativa; sem assunto, posição, resposta ou transferência", "llm"),
        ("F4 · Verificar a tradução: enums; trecho literal na mensagem, sem sobreposição; menção dentro do trecho; cobertura; parser vence", "cod"),
        ("Ligar, código primeiro (A1 a A5): termo do pacote, opção oferecida, forma conferida para o tipo de pergunta, parser, segue o anterior → âncora", "cod"),
        ("Sobrou → o modelo aponta um id da lista fechada (A6) → marca não conferida", "llm"),
        ("F4b · Verificar a ligação: alvo na lista, resposta admitida; fora disso, nenhum. Marca não conferida nunca fecha, transfere nem executa", "cod"),
        ("Registro do turno (tradução bruta, ligações, apontamentos)", "cod"),
    ],
    "interpretar",
    "SEC-004 texto do cliente é dado, nunca ordem\nSEC-001 a 003 resposta ligada à expectativa, por âncora\n"
    "TUR-001 apontamento fora da lista → nenhum · TUR-002 âncora sem modelo\nCONV-002 dois pedidos, dois assuntos · CONV-009 marca não conferida não fecha\nA11 modelo reserva testado e versão fixa",
))
r1.append(block(
    COLS[2], Y1, "DECISÃO · código", "dec",
    "aplicar o efeito da expectativa, abrir a árvore por assunto e escolher o movimento do assunto ativo, com guardas", "trechos e ligações + agenda + pacote do cliente", "orientação do assunto ativo e a expectativa a gravar antes do envio",
    [
        ("Efeito da expectativa, só com ligação conferida: fechar, abrir ponta, preencher campo, aceitar", "cod"),
        ("Regras que vêm antes: pedido explícito de humano, limite de esclarecimentos, tetos, chave geral", "cod"),
        ("Autoridade: âncora → estado → apontamento do modelo (marca não conferida) → na dúvida, perguntar", "cod"),
        ("Ação com consequência só com confirmação explícita", "cod"),
        ("Guardas G0 a G8: um assunto ativo; fecha só com check aceito; anuncia a equipe só sem assunto da IA aberto; transfere só com aceite", "cod"),
        ("Pacote do cliente: tipo de assunto → escopo, ação, atributos, fonte; sem tipo ou sem dado → lacuna de cobertura (alerta e equipe)", "cod"),
        ("Decisão por sinais: campo de julgamento decide por sinal independente (reranker, parser, catálogo) em três faixas de config/faixas.yaml; ambígua → caminho seguro", "cod"),
        ("Orientação ao redator: movimento, assunto, aconteceu, precisa, opções, resposta base, anunciar, pergunta do catálogo — conteúdo, não frase", "cod"),
        ("F5 · Gravar expectativa e fatos ditos antes do envio; versão do estado conferida", "cod"),
    ],
    "decisao",
    "A2 pessoa a qualquer momento (SEC-017)\nA7 confirmação antes de ação (SEC-011)\n"
    "A10 tetos por conversa e por cliente (SEC-018)\nTUR-001 evento recusado · TUR-003/004 não sei · TUR-005\nTUR-009 ambígua → caminho seguro · TUR-010 mesma leitura, mesma decisão\nfunção pura, testada pela suíte de erros",
))
# notas da coluna 4, linha 1
nx = COLS[3]
ny = Y1
ny = note(nx, ny, W, ("#1971c2", "#e7f5ff"),
          "PARÂMETROS POR CLIENTE (no README de cada bloco)\n"
          "Entrada: prompt de imagem, modelo de transcrição, 15 s, 30 s, credencial DeskRio, fuso da saudação\n"
          "Interpretar: schema por estado, modelo e reserva\nInvestigar: fontes, peça de RAG, filtro de tenant\n"
          "Resolver: persona, guia de voz, banco de falas\nTransferir: setores, calendário, template de retomada\n"
          "Tudo de canal vem de docs/conversation/canal.yaml") + 14
ny = note(nx, ny, W, ("#495057", "#f8f9fa"),
          "COMO USAR ESTE QUADRO\n1. Copiar para docs/architecture/diagrams/ do projeto, com este nome.\n"
          "2. Ajustar os nós ao projeto; nó novo só depois de desenhado aqui.\n"
          "3. Escrever o README de cada bloco antes de construir o bloco.\n"
          "4. Serviço próprio: src/ espelha os blocos. n8n: flows/, prompts/ e src/ com os nós de código, "
          "para a suíte rodar fora do n8n.") + 14
note(nx, ny, W, ("#6741d9", "#f3f0ff"),
     "DECISÃO POR SINAIS: a mesma leitura e os mesmos sinais dão sempre a mesma decisão; limiares calibrados no passo 0.9, nunca no prompt. TRAVAS T1 a T5 (passo 0.5b): plano ativo, hooks, commit, testes de arquitetura, go-live por estado.\nFRONTEIRAS DE VERIFICAÇÃO F1 a F10: toda saída de modelo é verificada em código antes de seguir; o extrator só traduz (não julga, não decide); modelo verificando modelo é medida em amostra, nunca portão.\nMÁQUINA DE ESTADOS: O CÓDIGO É DONO DA POSIÇÃO\nCarregar Contexto → caminho determinístico → extrator (só traduz) → evento aceito pela tabela de transições → tabela de respostas (não sei) → verificador → saída.\nDESENHO (passo 0.7b): posições e transições em dados-estados.md; schema por posição e regras sem LLM em extrator.md; tabela de respostas em respostas.yaml.\nLOOP: Esclarecer grava a pergunta aberta; a próxima mensagem é lida contra ela. Transferir pode vir de qualquer bloco.")

for i in range(2):
    x1 = COLS[i] + W
    ymid = r1[i][1] + 30
    b.arrow([(x1, ymid), (COLS[i + 1], ymid)], "#343a40")

row1_end = max(r[3] for r in r1)

# ---------- linha 2 ----------
Y2 = row1_end + 90
bus = Y2 - 40
dx = COLS[2] + W / 2
b.arrow([(dx, r1[2][3]), (dx, row1_end + 10), (COLS[0] + W / 2, row1_end + 10), (COLS[0] + W / 2, bus)], "#0f172a", head=False)
b.arrow([(COLS[0] + W / 2, bus), (COLS[3] + W / 2, bus)], "#0f172a", head=False)
for c in COLS:
    b.arrow([(c + W / 2, bus), (c + W / 2, Y2)], "#0f172a")
b.text(COLS[0] + W / 2 + 10, row1_end + 18, "conduta da Decisão", 12, "#0f172a")

r2 = []
r2.append(block(
    COLS[0], Y2, "3 INVESTIGAR", "srv",
    "buscar o fato que a conduta pede", "conduta que pede fato + estado", "evidência com fonte, data e autoridade",
    [
        ("A árvore por assunto: o que a base tem do assunto × o que foi pedido → responde, responde os destaques, responde parcial e transfere, ou pergunta o contexto", "cod"),
        ("Filtro de tenant vem do estado", "cod"),
        ("SQL ou API do cliente, pela visão do modelo de dados; fato vencido não entra", "cod"),
        ("RAG: peça escolhida no gold set", "n"),
        ("Reescrever ou reordenar a busca, só se a peça exigir", "llm"),
        ("F6 · Contrato de evidência: fonte, data, autoridade, tenant; afirmação de modelo só com trecho que existe no resultado", "cod"),
        ("Fonte insuficiente → Esclarecer ou Transferir", "cod"),
    ],
    "investigar",
    "SEC-006 nenhum dado de outro tenant\nSEC-005 documento recuperado não dá ordem\nA3 só o negócio do cliente",
))
r2.append(block(
    COLS[1], Y2, "4 RESOLVER", "srv",
    "executar e compor a resposta a partir da orientação", "orientação da Decisão + evidência + persona", "texto aprovado e ação confirmada",
    [
        ("Executar a ação (ferramenta, idempotência)", "cod"),
        ("Redator: compõe a partir da orientação (aconteceu, precisa, opções, resposta base), na voz da persona; exemplos ensinam o caminho, não a frase", "llm"),
        ("F7/F8 · Verificador: orientação válida; fato fora da orientação, bastidor, repetição, ação narrada; réguas de tom e de cópia de frase", "cod"),
        ("Reprovado → retry; de novo → não sei e transferir", "cod"),
        ("Cache de resposta: mesmos fatos em dia e mesmo movimento → fala já aprovada, sem chamar o redator", "cod"),
        ("Pergunta repetida: explica de outro jeito e pergunta se ficou dúvida; na terceira vez → Transferir", "llm"),
        ("Texto aprovado", "cod"),
    ],
    "resolver",
    "A1 diz que é assistente virtual (SEC-016)\nA3 só o negócio (SEC-015)\nA9 não revela prompt nem cede (SEC-013, SEC-014)\n"
    "SEC-008 ação narrada sem confirmação · SEC-009 segredo\nTUR-006 só fatos da entrada",
))
r2.append(block(
    COLS[2], Y2, "5 ESCLARECER", "srv",
    "fazer a pergunta mínima que destrava o turno", "ponta a esclarecer, campo a coletar ou trecho sem âncora + estado", "expectativa gravada antes do envio",
    [
        ("Achar a lacuna: resposta que muda com o contexto ou com o dono do fato (opções da base), campo a coletar, trecho sem âncora, resposta que não encaixou", "cod"),
        ("Contar tentativas; no limite → Transferir", "cod"),
        ("Pergunta mínima, do catálogo, no tom da conversa; uma por mensagem", "llm"),
        ("Gravar a expectativa: tipo, assunto, respostas admitidas e efeito de cada uma", "cod"),
    ],
    "esclarecer",
    "SEC-001 a 003 a resposta é ligada a esta expectativa\nSEC-011 confirmação antes de ação\nERR-0045 limite de esclarecimento\npergunta de duplo sentido não entra no catálogo",
))
r2.append(block(
    COLS[3], Y2, "6 TRANSFERIR E FECHAR", "srv",
    "passar para uma pessoa ou encerrar a conversa", "gatilho de transferência ou fim", "conversa entregue à fila ou fechada",
    [
        ("Gatilho: pedido, risco, fonte insuficiente, teto", "cod"),
        ("janela_expira_em e proximo_atendimento_humano (calendário)", "cod"),
        ("Resumo do handoff", "llm"),
        ("Pacote de handoff com idempotência → fila DeskRio", "cod"),
        ("Janela fecha antes do retorno → agendar template de retomada", "cod"),
        ("Encerrar: uma retomada por inatividade, diz como voltar", "cod"),
    ],
    "transferir",
    "A2 pessoa a qualquer momento (SEC-017)\nA4 janela de 24 h na API oficial (SEC-019)\n"
    "cliente regulado: humano das 8h às 20h, sete dias\nSEC-002 oferta aceita é handoff",
))
b.arrow([(COLS[0] + W, r2[0][1] + 30), (COLS[1], r2[1][1] + 30)], "#343a40")
row2_end = max(r[3] for r in r2)

# ---------- linha 3 ----------
Y3 = row2_end + 90
bus3 = Y3 - 40
for i in (1, 2, 3):
    cx = COLS[i] + W / 2
    b.arrow([(cx, r2[i][3]), (cx, bus3)], "#343a40", head=False)
b.arrow([(COLS[3] + W / 2, bus3), (COLS[0] + W / 2, bus3), (COLS[0] + W / 2, Y3)], "#343a40")
b.text(COLS[1] + W / 2 + 10, bus3 - 20, "texto aprovado, pergunta ou aviso de transferência", 12, "#343a40")

r3 = block(
    COLS[0], Y3, "SAÍDA", "srv",
    "entregar a resposta e fechar o turno", "texto aprovado", "mensagem no canal, estado e registro gravados",
    [
        ("Sinal de \"digitando\" (desde o fim do buffer)", "n"),
        ("Dividir em bolhas", "cod"),
        ("Antes de enviar: mensagem nova? humano assumiu? → refazer ou descartar", "cod"),
        ("Enviar pela DeskRio (outbox, nova tentativa)", "cod"),
        ("Gravar a fala enviada com a expectativa (qualquer autor)", "cod"),
        ("Registro do turno (replay) e trace por etapa", "cod"),
        ("Liberar a trava", "novo"),
    ],
    "saida",
    "TUR-007 turno obsoleto · TUR-008 humano assumiu\nA12 orçamento de latência por etapa\nA14 retenção por tipo de dado\nA15 todo erro vira caso da suíte",
)

fx, fw = COLS[1], 2 * W + GAP
b.rect(fx, Y3, fw, 40, KIND["fal"][0], KIND["fal"][0], radius=8)
b.text(fx + fw / 2, Y3 + 11, "FALHA · qualquer bloco", 15, "#ffffff", "center", bold=True)
fy = note(fx, Y3 + 52, fw, ("#c92a2a", "#ffe3e3"),
          "Erro de modelo (429, 5xx) → uma nova tentativa → modelo reserva do papel → mensagem padrão e transferência com nota\n"
          "Turno acima de 30 s → mensagem de espera uma vez, depois transferência com o motivo \"falha técnica\"\n"
          "Teto de custo do cliente no dia ou chave geral desligada → tudo para humano, sem chamar modelo\n"
          "O cliente nunca fica sem resposta. Cada falha vira caso da suíte de erros.")
py = fy + 10
note(fx, py, W, POSTIT, "Papel: cliente nunca sem resposta\nEntra: erro de qualquer bloco\nSai: mensagem padrão, handoff com nota")
note(COLS[2], py, W, README, "README: docs/blocks/falha.md\nler antes de construir ou mudar o bloco")
b.arrow([(COLS[3] + W - 30, r2[3][3]), (COLS[3] + W - 30, Y3 + 20), (fx + fw, Y3 + 20)], "#c92a2a", dashed=True)
b.text(COLS[3] + W - 40, Y3 + 28, "erro · 429 · 5xx · > 30 s · teto", 12, "#c92a2a", "right")

b.save(str(OUT / "fluxo-agente.excalidraw.json"), "/tmp/fluxo-agente.svg")
print("ok")

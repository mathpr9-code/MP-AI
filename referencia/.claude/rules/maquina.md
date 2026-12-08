---
paths:
  - "src/**"
  - "config/**"
  - "docs/conversation/**"
  - "docs/architecture/dados-estados.md"
  - "docs/architecture/extrator.md"
---

# Máquina de estados, decisão e fronteiras

- A posição só muda por `apply_event` com evento aceito na tabela de transições; evento fora dela é recusado e
  registrado. Nenhum modelo escreve posição.
- A resposta sai de `docs/conversation/respostas.yaml` por intenção; sem entrada, não sei e transferência.
- Toda saída de modelo passa pela fronteira antes de seguir: `verify_envelope` (F3), `verify_extraction` (F4),
  `apply_event` (F5), `verify_guidance` e `verify` (F7 e F8), `before_send` (F9). Fronteira nova nasce com caso na
  suíte de erros.
- Campo que muda o caminho do atendimento decide por `decidir_campo`, com sinal independente do extrator. Limiares só
  em `config/faixas.yaml`, nunca no código; na faixa ambígua, o caminho seguro.
- Limiar muda só com `scripts/calibrar_faixas.py`, relatório e estabilidade em cinco passagens (mesmo desfecho em pelo
  menos 99%).
- Decisão é função pura: sem LLM, sem I/O, testável por completo.

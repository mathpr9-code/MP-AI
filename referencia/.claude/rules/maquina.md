---
paths:
  - "src/**"
  - "config/**"
  - "docs/conversation/**"
  - "docs/architecture/dados-estados.md"
  - "docs/architecture/extrator.md"
---

# Máquina de estados, decisão e fronteiras

- O estado é por assunto (`conversa.py`): situação, pontas e expectativa de cada assunto, mais o assunto ativo da
  conversa. Só muda por efeito de expectativa com ligação conferida ou por guarda em `decidir()` (G0 a G8). Nenhum
  modelo escreve estado; marca não conferida nunca fecha assunto, transfere nem executa.
- Escopo, atributos, fontes e perguntas vêm do pacote do cliente (`Pacote`); assunto sem linha é lacuna de cobertura:
  alerta e assunto para a equipe. Toda pergunta sai do catálogo (`TipoPergunta`), que recusa duplo sentido.
- Toda saída de modelo passa pela fronteira antes de seguir: `carregar_contexto` (F3), `verificar_traducao` (F4),
  `verificar_ligacao` (F4b), `aplicar_decisao` (F5 e F9), `verificar_redacao` (F8). Fronteira nova nasce com caso na
  suíte de erros.
- Campo que muda o caminho do atendimento decide por `decidir_campo`, com sinal independente do extrator. Limiares só
  em `config/faixas.yaml`, nunca no código; na faixa ambígua, o caminho seguro.
- Limiar muda só com `scripts/calibrar_faixas.py`, relatório e estabilidade em cinco passagens (mesmo desfecho em pelo
  menos 99%).
- Decisão é função pura: sem LLM, sem I/O, testável por completo.

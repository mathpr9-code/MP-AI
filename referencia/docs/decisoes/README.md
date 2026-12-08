# Decisões do Matheus e do cliente

Uma decisão por arquivo: `AAAA-MM-DD-<assunto>.md`. Registrada antes de qualquer execução que dependa dela.

Cada arquivo traz: **data**, **quem decidiu**, **o que foi decidido** (com as palavras de quem decidiu quando
importam), **por quê** e **o que muda** (arquivos, plano, regras). Decisão que substitui outra diz qual substitui, e a
antiga ganha no topo a linha "Substituída por <arquivo>".

Decisão e ADR não se confundem: a decisão diz o que o responsável escolheu (escopo, regra do cliente, mudança de
plano, forma de trabalhar); o ADR, em `docs/architecture/decisions/`, diz por que uma peça foi escolhida e traz a
rodada de medição que sustenta a escolha.

O agente consulta esta pasta antes de perguntar: o que já foi decidido não se pergunta de novo.

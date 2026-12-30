# Critérios da auditoria antes do deploy

O comando é `python scripts/auditar.py`. Cada linha abaixo é um item; a auditoria só é gravada com todos verdes.
Quem grava o registro é o comando: esta pasta é protegida pela trava, e registro não se edita à mão.

| Item | Critério de aprovação | Ferramenta |
|---|---|---|
| Árvore de trabalho limpa | Nada fora de commit, exceto os registros | git |
| Bibliotecas | Toda linha do `requirements.txt` com versão fixa e igual à instalada | `scripts/auditar.py` |
| Compatibilidade | Nenhum conflito entre as bibliotecas instaladas | `pip check` |
| Testes | Suíte inteira verde: erros, conversa, alcance, restrições, arquitetura | `pytest` |
| Código limpo | Nenhum aviso | `ruff` |
| Segurança do código | Nenhum achado de severidade média ou alta em `src` e `scripts` | `bandit -ll` |
| Dependências | Nenhuma vulnerabilidade conhecida | `pip-audit` |
| Instruções, passo e árvore | As três conferências sem problema | `conferir_instrucoes.py`, `conferir_passo.py`, `conferir_arvore.py` |
| Travas | Toda trava bloqueia o que deve e libera o que deve | `.claude/hooks/prova.sh` |
| Conversas reais | Replay sem divergência e sem turno pulado, quando o plano declara as conversas | `scripts/replay.py` |

## Exceções

Exceção só com decisão do Matheus em `docs/decisoes/`, dizendo o item, o motivo e até quando vale. O comando não
tem opção para pular item.

## Go-live

`python scripts/auditar.py --conferir` passa só se existe auditoria aprovada do commit que vai subir e, depois dela,
só mudaram registros.

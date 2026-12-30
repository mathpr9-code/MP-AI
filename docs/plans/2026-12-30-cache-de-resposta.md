# Plano — cache de resposta na referência

**Data:** 30/12/2026
**Decisão:** `docs/decisoes/2026-12-30-cache-de-resposta.md`
**Aprovado por:** Matheus Pereira Ribeiro, em 30/12/2026, com `autorizo` ("primeiro mata tudo, depois manda os arquivos").
**Regra no texto:** seção "Cache de resposta" do `docs/FRAMEWORK.md`, com as fontes.

## O que é construído

| Item | O quê | Onde |
| --- | --- | --- |
| 1 | O fato passa a levar a data de atualização e a marca de dado pessoal | `referencia/src/mp_agent/conversa.py`, `dados.py` |
| 2 | A chave do cache: cliente, movimento, pergunta, fatos com a data de atualização, momento do cliente e versões do prompt, do modelo e da persona. Sem chave quando a fala não pode ser reaproveitada | `referencia/src/mp_agent/cache.py` |
| 3 | O cache: guarda a fala só depois de aprovada, com prazo; conta acertos e faltas | `referencia/src/mp_agent/cache.py` |
| 4 | A fala do turno: procura no cache, senão chama o redator, confere e guarda | `referencia/src/mp_agent/cache.py` |
| 5 | Casos, escritos antes do código | `referencia/tests/test_cache.py` |
| 6 | A marca de dado pessoal vem da visão do modelo de dados | `referencia/db/migrations/0003_dado_pessoal.sql` |

## O que não entra no cache

Movimento que não é resposta (pergunta de esclarecimento, transferência, confirmação, ação); resposta parcial; pergunta
repetida; fala com marca não conferida; fala que anuncia outro assunto da conversa; fato marcado como dado pessoal.

## Critério de aceite

Casos CACHE-001 a CACHE-009 vermelhos antes e verdes depois; suíte inteira verde; auditoria aprovada.

## Fora deste plano

Onde o cache mora em produção (Valkey ou banco) e a medição da taxa de acerto e do custo por turno: são de cada
projeto. A referência guarda em memória, com a mesma interface.

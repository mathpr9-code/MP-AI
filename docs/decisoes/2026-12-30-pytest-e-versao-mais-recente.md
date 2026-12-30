# pytest na versão mais nova e observação de versão em todo projeto

**Data:** 30/12/2026
**Quem decidiu:** Matheus Pereira Ribeiro
**Vale para:** a referência (`referencia/requirements.txt`) e todo projeto que copia o modelo.

## Decisão

1. O `pytest` da referência sai da `8.3.4` e vai para a versão mais nova publicada, a `9.2.0`.
2. Todo projeto leva, no `requirements.txt`, uma observação: antes de fixar ou manter uma versão, conferir no PyPI
   se ela é a mais recente e rodar a auditoria. A versão continua fixa (`==`); a observação manda conferir, não
   afrouxa o número.

## Por quê

A auditoria da Fase 3 reprovou no `pip-audit`: o `pytest 8.3.4` tem a vulnerabilidade `PYSEC-2026-1845`, corrigida
na `9.0.3`. Versão fixada e esquecida envelhece com falha conhecida; a observação faz a conferência acontecer em
cada projeto.

## O que muda

- `referencia/requirements.txt`: `pytest==9.2.0` e a observação no topo.
- O texto da regra entra no `docs/FRAMEWORK.md` e no `referencia/AGENTS.md` na Fase 4 do plano
  `docs/plans/2026-12-30-base-documentada-dados-auditoria-e-arvore.md`, junto com o restante do texto.
- As outras bibliotecas fixadas não mudam por esta decisão.

## Fontes

- PyPI, [pytest](https://pypi.org/project/pytest/): versão mais nova em 30/12/2026, `9.2.0`.
- PyPA, [pip-audit](https://pypi.org/project/pip-audit/): ferramenta que acusou `PYSEC-2026-1845`.

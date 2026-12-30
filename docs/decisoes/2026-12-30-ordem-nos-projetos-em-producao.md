# Ordem de aplicação nos projetos que já estão em produção

**Data:** 30/12/2026
**Quem decidiu:** Matheus Pereira Ribeiro
**Vale para:** a Fase 6 do plano `docs/plans/2026-12-30-base-documentada-dados-auditoria-e-arvore.md`.

## Decisão

Quando a estrutura nova for levada aos projetos de IA que já rodam (Lívia, Lúcia e Chalezinho), a ordem é esta:

1. **Primeiro, a reestruturação das pastas.** Nada de melhoria nem de plano em andamento antes de a árvore do
   projeto estar no padrão.
2. **Depois, os planos que já estão ativos.** Eles continuam, mas enquadrados na estrutura nova: o que precisar
   mudar de plano segue a regra de substituição (plano novo em arquivo novo, antigo marcado como substituído, trava
   apontando para o novo).
3. **Modelo de dados:** é feito na Lúcia e no Chalezinho. Na Lívia não, porque a parte de dados dela já está
   mapeada.
4. **Vale também para o chatbot.** O pedido do Framework Chatbot traz a mesma ordem.

## Por quê

Reorganizar as pastas no meio de uma melhoria mistura duas mudanças e tira do agente a referência de onde cada coisa
está. Com a árvore no padrão primeiro, os planos ativos e o modelo de dados já nascem no lugar certo.

## O que muda

O prompt e a orientação de cada projeto (Fase 6) seguem essa ordem e dizem, por projeto, se o passo do modelo de
dados entra. O plano não muda: esta decisão orienta como a Fase 6 é entregue.

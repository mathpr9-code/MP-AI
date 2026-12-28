# Fase 5 só a estrutura; Fase 6 começa pelos "regenerar" e pelo Framework Chatbot

**Data:** 28/12/2026
**Quem decidiu:** Matheus

## Decisão

1. **Fase 5 (medição e replay) entrega só a estrutura.** O framework é universal e é guia, não via de regra: cada
   agente tem o seu gold set, o seu formato, o seu tamanho e as suas particularidades. Fica na referência o que não
   muda de agente para agente (`medicao.py`, `scripts/medir_traducao.py`, `scripts/replay.py`,
   `docs/evals/gold/FORMATO.md` como formato de partida); quem chama o modelo é uma função que cada agente fornece.
   Medir de verdade acontece em cada agente, quando ele estiver no desenho novo, com registro do turno e Langfuse.
2. **Fase 6 (fluxos) começa pela metodologia nos materiais que geram e regeneram projetos**, nesta ordem:
   a página do Notion "Regenerar as instruções de um projeto de IA" (feita daqui, edição pontual); o repositório
   `framework-chatbot` (do Matheus; daqui sai só o pedido com as seções novas, para ele rodar no VS Code e integrar
   ao plano ativo); e, depois do Framework Chatbot, a página "Reorganizar as instruções de um projeto de chatbot",
   que aponta para as seções dele. Só então os fluxos do n8n e os agentes em produção, um a um.
3. Para os projetos já abertos, o caminho é o mesmo: as seções novas do framework entram como pendências no plano
   ativo de cada um, pelo roteiro "Alinhar ao framework, tópico a tópico" das páginas de regenerar.

## Por quê

A Fase 5 real precisa de dado que ainda não existe no formato novo; escrever mais do que a estrutura seria inventar
o gold set de cada cliente. E os projetos novos e antigos nascem ou se realinham pelas páginas de regenerar e pelo
Framework Chatbot: se a metodologia não entra lá, ela não chega aos agentes.

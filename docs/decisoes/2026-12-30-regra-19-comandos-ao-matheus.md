# Regra 19: o agente entrega o comando, o Matheus roda

**Data:** 30/12/2026
**Quem decidiu:** Matheus Pereira Ribeiro (`autorizo` em 30/12/2026, 15h53)
**Vale para:** o framework de IA (MP-AI) e o Framework Chatbot, e todo projeto construído com eles.

## Decisão

O agente de código não roda por conta própria o comando que mexe no que é do Matheus: instalar o que é protegido,
enviar ao GitHub, deploy, banco, n8n e segredos. Ele entrega o comando pronto, diz onde rodar (terminal do WSL, ou
Git Bash quando for o caso) e o que deve aparecer; o Matheus roda e devolve a saída. Testes, conferências e
auditoria continuam com o agente, para ele provar o próprio trabalho antes de propor.

A regra 4 passa a dizer "contexto ou dono do fato", como o resto do texto.

## Por quê

Pedido do Matheus em 30/12 ("sempre me passar os comandos e eu rodo, no terminal ou no Git Bash quando necessário").
O alcance é o da proposta que acompanhou o `autorizo`: os comandos que mudam algo dele. Se ele quiser todo comando,
esta decisão é substituída.

## O que muda

- Regra 19 no bloco "Regras do framework — uma por etapa" do `docs/FRAMEWORK.md` e no modelo `referencia/AGENTS.md`
  (passo `ref-10`), no Notion e no pedido ao Framework Chatbot.
- Fecha o ponto em aberto da decisão `2026-12-30-auditoria-e-releitura-antes-da-entrega.md`.
- O que já prova a regra: a T2 barra o protegido, o banco, o n8n e as chaves; a T5, o deploy. O envio simples ao
  GitHub não tem trava própria: fica na regra.

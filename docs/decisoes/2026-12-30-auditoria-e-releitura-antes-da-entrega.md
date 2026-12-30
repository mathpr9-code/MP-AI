# Auditoria e releitura linha a linha antes de qualquer entrega; comandos passados ao Matheus

**Data:** 30/12/2026
**Quem decidiu:** Matheus Pereira Ribeiro
**Vale para:** o framework de IA (MP-AI) e o Framework Chatbot, e todo projeto construído com eles.

## Decisão

1. Antes de entregar qualquer coisa ao Matheus, é regra rodar a auditoria.
2. A releitura é linha a linha, não por assunto.
3. Só depois da auditoria e da releitura os materiais (prompts, orientações, pedidos) são enviados.
4. Não há teste em Windows: o trabalho é no Linux (decisão `2026-12-30-trabalhar-no-linux-pelo-wsl.md`).
5. Regra nova nos dois frameworks: o agente de código passa os comandos ao Matheus, e o Matheus roda, no terminal
   ou no Git Bash quando necessário.

## Por quê

Em 30/12 os prompts foram entregues com a auditoria cobrindo só o commit do código e com a releitura feita por
assunto. O Matheus quer a ordem fixa: auditoria, releitura linha a linha, entrega.

## O que muda

- Os itens 1 a 4 valem desde já no trabalho deste repositório.
- O item 5 entra no bloco "Regras do framework — uma por etapa" do `docs/FRAMEWORK.md`, no modelo
  `referencia/AGENTS.md`, no Notion e no pedido ao Framework Chatbot, depois de o Matheus aprovar o texto.
- Em aberto, a confirmar com o Matheus antes de escrever a regra: o alcance do item 5 (todo comando, ou os comandos
  que mexem no que é dele: instalação do que é protegido, commit, envio, deploy, banco e segredos).
- "Windows sem teste" deixa de constar como pendência.

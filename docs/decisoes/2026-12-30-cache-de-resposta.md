# Cache de resposta para perguntas recorrentes

**Data:** 30/12/2026
**Quem decidiu:** Matheus Pereira Ribeiro
**Vale para:** agente de IA e chatbot, com mais peso no chatbot.

## Decisão

O framework passa a tratar o cache de resposta como parte da estrutura, não só como uma linha de tabela: pergunta
recorrente, cuja informação não mudou, não gera resposta nova a cada vez.

## Por quê

Na prática dos atendimentos, a maior parte das mensagens repete as mesmas perguntas: de 50 interações, cerca de 35
são as mesmas dúvidas. Gerar uma resposta nova para cada uma gasta modelo sem necessidade.

## O que muda

- Hoje o texto só diz: pergunta normalizada → resposta, para FAQ estável; invalidar quando a fonte muda; nunca para
  dado pessoal. Falta ligar o cache ao modelo de dados (a resposta guardada vale enquanto os fatos dela não mudam) e
  dizer quando ele não se aplica (fala que muda com o momento do cliente, dado pessoal, resposta parcial).
- Antes de virar regra, o desenho é confrontado com fonte documentada, como as outras ideias vindas da prática.
- Entra como plano próprio em `docs/plans/`, aprovado antes de qualquer código. Nada é construído por esta decisão.

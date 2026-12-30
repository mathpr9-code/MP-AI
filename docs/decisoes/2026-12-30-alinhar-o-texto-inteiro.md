# Alinhar o texto inteiro do framework ao que foi definido em 30/12

**Data:** 30/12/2026
**Quem decidiu:** Matheus Pereira Ribeiro
**Vale para:** `docs/FRAMEWORK.md` e a página do Notion.

## Decisão

A releitura linha a linha achou trechos que não acompanharam as decisões de 30/12 e trechos antigos, de antes de
28/12, que ficaram com o vocabulário e a numeração de versões anteriores. O Matheus mandou corrigir tudo: o
framework tem de estar alinhado e registrado com o que foi definido.

## Por quê

A auditoria confere código, testes, bibliotecas, travas, árvore e replay; não lê o texto. A coerência do texto
dependia só da releitura, e as releituras anteriores foram por assunto.

## O que muda

1. A faixa "modelo de dados" entra nas três descrições do quadro.
2. "Contexto ou dono do fato" passa a aparecer em todo trecho que fala da pergunta de escolha.
3. Pedido amplo: o movimento `offer_paths`, o exemplo de entrada ampla e a política de menus dizem o mesmo que a
   decisão de 30/12 (responder com os itens em destaque).
4. Fato já dito: o verificador e a métrica ganham a exceção da pergunta repetida.
5. A chave do cache cita a pergunta do catálogo, como no código.
6. "Sete movimentos" vira "nove", que é o que a lista tem.
7. Três números de passo antigos são trocados pelos atuais (0.7b, 0.8 e 0.8).
8. Vocabulário de antes de 28/12: SEC-001 sem o campo `responde_a`; os padrões de reparo com os atos da lista
   fechada; "schema da posição" vira o schema único; "intenção" e "evento" viram tipo de assunto e trechos.
9. Os nós de mídia e de buffer constam como documentados, que é o que estão.
10. Langfuse Cloud obrigatório em todo trecho; LangSmith e Phoenix ficam só como comparação.
11. Os portões G1 a G5 da rubrica são separados, por escrito, das guardas G0 a G8.
12. Saem os nomes de clientes reais do texto público.

Fica com o Matheus: `.claude/rules/framework.md` (arquivo protegido) ainda diz "regras 0 a 17" e não cita o passo
0.6b. A regra 4 do bloco e a regra nova dos comandos entram quando ele aprovar o texto, porque mudam também o
modelo `referencia/AGENTS.md`.

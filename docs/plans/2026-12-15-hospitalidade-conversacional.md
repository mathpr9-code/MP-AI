# Hospitalidade conversacional no framework de IA

Aprovado por Matheus Pereira Ribeiro em 15/12/2026 (escolhas: seção mais passo da Etapa 0; rubrica de 12 critérios;
"você" formal como tratamento padrão). Decisão: `docs/decisoes/2026-12-15-hospitalidade-conversacional.md`.

## Framework (`docs/FRAMEWORK.md` e Notion, no mesmo dia)

1. Seção nova "Hospitalidade conversacional — o piso de toda conversa", em "Construção conversacional", depois das
   dez etapas: as três camadas, os dez comportamentos do piso, tratamento padrão, leitura do momento (tabela e como
   entra na arquitetura), forma no WhatsApp, gold set elevado, quadro "assim sim / assim não" com exemplos fictícios.
2. Dez etapas: a etapa 2 cita o piso; a etapa 6 cita a leitura do momento.
3. Abertura: "cliente só cumprimentou" deixa de perguntar "como posso ajudar" e passa a convidar sem fórmula.
4. Guia de voz: `tratamento` com o padrão, `emoji` como parâmetro explícito.
5. Rubrica de naturalidade: 12 critérios, portões G1 a G5 e regras de forma F1 a F10 (as F do piso não se confundem
   com as fronteiras F1 a F10: passam a se chamar R-F1 a R-F10).
6. Contrato mínimo do extrator: campo `momento` com evidência.
7. Passos 0.6 (anotar momento e movimento nas conversas lidas) e 0.8 (gold set elevado quando não há material bom).
8. Regra 9 do bloco: core e persona separados, e toda fala respeita o piso de hospitalidade e a leitura do momento.
9. Tabela de skills e Fontes, com data de consulta.

## Modelo de projeto (`referencia/`)

10. `referencia/AGENTS.md`: regra 9 igual à do framework.
11. `referencia/.claude/skills/hospitalidade-conversacional/SKILL.md`: o piso, a leitura do momento, a forma, os
    portões e a rubrica, prontos para o agente de código usar ao escrever falas, exemplos e casos.

## Fora deste repositório

12. Página de Skills do Notion: página da skill, apontando para a pesquisa, que fica fixa.
13. Framework Chatbot: prompt para a sessão do chatbot (o repositório é só leitura daqui).
14. Skill `mp-michelin-hospitality`: divergências (listas, emoji, próximo passo em toda resposta, "Service
    Pillars") ficam em pendências.

## Fechamento

15. `python scripts/dividir_framework.py`; `pytest` em `referencia/`; releitura do framework; histórico e
    pendências; um commit.

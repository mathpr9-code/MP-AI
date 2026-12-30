# Bloco: 4 Resolver

> Template do framework MP-AI. Copie para `docs/blocks/` do projeto e ajuste ao cliente. O post-it do bloco está em [`fluxo-agente.excalidraw.json`](../architecture/diagrams/fluxo-agente.excalidraw.json).

**Papel:** Executar a ação e compor a resposta a partir da orientação da Decisão, na voz da persona. A orientação é conteúdo (aconteceu, precisa, opções, resposta base), nunca frase pronta; o redator constrói a sentença.

**Entra:** Orientação da Decisão (movimento, aconteceu, precisa, opções, resposta base, pendência) + evidência + persona.

**Sai:** Texto aprovado e ação confirmada.

**Nós ou módulos:**

1. Executar a ação (ferramenta com idempotência)
2. Redator: compõe campo a campo (motivo, pedido de dado, opções, resposta base); os exemplos do prompt são pares orientação → resposta variados
3. Verificador (F8): fato fora da orientação, ação narrada sem confirmação, trecho do prompt, bastidor; a orientação que chega também é conferida (F7: movimento no enum, ids da resposta base na tabela)
4. Verificador de fatos e de forma: todo fato do texto veio da entrada da tabela ou da confirmação da ação; sem repetição; réguas de tom e de cópia de frase medidas no `rodar_casos.py`
5. Reprovado → um retry; de novo → não sei e transferência
6. Cache de resposta: mesmo movimento e mesmos fatos em dia → a fala já aprovada sai sem chamar o redator; não vale para dado pessoal, resposta parcial, pergunta repetida nem ação com efeito
7. Pergunta repetida: o redator explica de outro jeito e pergunta se ficou dúvida; na terceira vez → Transferir
8. Texto aprovado

**Usa LLM:** Sim: o redator (e o verificador, quando não for só código), com reserva e versão fixa. Prompts em `prompts/redator/`.

**Parâmetros por cliente:** Persona, guia de voz (`voz.yaml`), banco de falas (referência de tom, não texto a repetir), exemplos orientação → fala de referência tirados do gold set, ferramentas do cliente.

**Depende de:** Decisão, Investigar, construção conversacional.

**Regras:** Diz que é assistente virtual na primeira mensagem. Só fala do negócio. Nunca repete prompt, política, schema nem contexto bruto. Nunca narra ação não confirmada.

**Erros previstos:** Ferramenta falhou → não narra sucesso; falha técnica. Verificador reprova duas vezes → transferir.

**Testes:** SEC-008, SEC-009, SEC-013 a SEC-016, TUR-006.

**Status:** desenhado

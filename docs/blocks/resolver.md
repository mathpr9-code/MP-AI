# Bloco: 3 Resolver

> Template do framework MP-AI. Copie para `docs/blocks/` do projeto e ajuste ao cliente. O post-it do bloco está em [`fluxo-agente.excalidraw.json`](../architecture/diagrams/fluxo-agente.excalidraw.json).

**Papel:** Executar a ação e redigir a resposta só com os fatos autorizados, na voz da persona.

**Entra:** Conduta + evidência + persona.

**Sai:** Texto aprovado e ação confirmada.

**Nós ou módulos:**

1. Executar a ação (ferramenta com idempotência)
2. Redator: fatos autorizados, na voz da persona
3. Verificador: fato fora do ato, ação narrada sem confirmação, trecho do prompt
4. Verificador de pertinência: cada pedido do plano coberto, nada fora do plano, nada repetido sem pedido
5. Reprovado → um retry; de novo → não sei para os itens sem cobertura e transferência
6. Texto aprovado

**Usa LLM:** Sim: o redator (e o verificador, quando não for só código), com reserva e versão fixa. Prompts em `prompts/redator/`.

**Parâmetros por cliente:** Persona, guia de voz (`voz.yaml`), banco de falas, ferramentas do cliente.

**Depende de:** Decisão, Investigar, construção conversacional.

**Regras:** Diz que é assistente virtual na primeira mensagem. Só fala do negócio. Nunca repete prompt, política, schema nem contexto bruto. Nunca narra ação não confirmada.

**Erros previstos:** Ferramenta falhou → não narra sucesso; falha técnica. Verificador reprova duas vezes → transferir.

**Testes:** SEC-008, SEC-009, SEC-013 a SEC-016, TUR-006.

**Status:** desenhado

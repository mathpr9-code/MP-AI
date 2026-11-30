# Bloco: Falha

> Template do framework MP-AI. Copie para `docs/blocks/` do projeto e ajuste ao cliente. O post-it do bloco está em [`fluxo-agente.excalidraw.json`](../architecture/diagrams/fluxo-agente.excalidraw.json).

**Papel:** Garantir que o cliente nunca fica sem resposta.

**Entra:** Erro de qualquer bloco.

**Sai:** Mensagem padrão e handoff com nota do motivo.

**Nós ou módulos:**

1. 429 ou 5xx → uma nova tentativa → modelo reserva do papel
2. Turno acima de 30 s → mensagem de espera uma vez, depois transferência
3. Teto de custo do dia ou chave geral desligada → tudo para humano, sem chamar modelo
4. Mensagem padrão e transferência com nota
5. Cada falha vira caso da suíte de erros

**Usa LLM:** Não.

**Parâmetros por cliente:** Mensagem padrão, fila de reserva, tetos.

**Depende de:** Todos os blocos.

**Regras:** Nunca expõe erro técnico ao cliente.

**Erros previstos:** Fila de reserva indisponível → mensagem padrão com o horário de retorno.

**Testes:** SEC-018 e casos de falha técnica da suíte.

**Status:** desenhado

# Bloco: Decisão

> Template do framework MP-AI. Copie para `docs/blocks/` do projeto e ajuste ao cliente. O post-it do bloco está em [`fluxo-agente.excalidraw.json`](../architecture/diagrams/fluxo-agente.excalidraw.json).

**Papel:** Aplicar o efeito da expectativa respondida, abrir e atualizar a árvore por assunto (com o Investigar) e escolher o movimento do assunto ativo, com guardas.

**Entra:** Trechos e ligações (F4, F4b) + agenda de assuntos, expectativa aberta e pacote do cliente.

**Sai:** Orientação do assunto ativo (movimento, fatos filtrados, assuntos a anunciar, pergunta do catálogo) e a expectativa a gravar antes do envio.

**Nós ou módulos:**

1. Efeito da expectativa aberta, só com ligação conferida: fechar assunto (sem ponta aberta; pergunta no mesmo turno vence o fecho), abrir a ponta escolhida, preencher o campo coletado, aceitar a ação ou a transferência
2. Regras que vêm antes: pedido explícito de humano com termo do pacote, limite de esclarecimentos, teto de turnos e de custo, chave geral
3. Ordem de autoridade: âncora (parser, opção, termo, forma conferida) → estado → apontamento do modelo (marca não conferida) → na dúvida, perguntar
4. Ação com consequência só com confirmação explícita; dado corrigido refaz a confirmação
5. Guardas G0 a G8: um assunto ativo por vez; responder só fato filtrado e ainda não dito; pedido sem atributo sai com os itens em destaque; resposta que muda com o contexto vira escolha com as opções da base; falta o atributo pedido, diz o que tem e anuncia a equipe; pergunta repetida sai de novo e, na terceira vez, vai para a equipe; fechar só com check aceito; anunciar a equipe só sem assunto da IA aberto; transferir só com aceite; marca não conferida nunca fecha, transfere nem executa
6. Pacote do cliente: tipo de assunto diz escopo, ação, atributos e fonte; sem linha ou sem dado, lacuna de cobertura (alerta e equipe); fato já dito não se repete
7. Decisão por sinais: campo de julgamento decide por sinal independente em três faixas de `config/faixas.yaml` (âncora, fora da lista, marca não conferida); na ambígua, o caminho seguro do campo
8. Verificação do que grava (F5): versão do estado igual à lida no início do turno; invariantes; versão mudou → nada grava, turno refeito
9. Orientação ao redator: movimento, assunto, aconteceu, precisa, opções, resposta base (fatos filtrados do assunto ativo), anunciar, pergunta do catálogo, entendido; conteúdo, nunca frase
10. Gravar a expectativa e os fatos ditos antes do envio

**Usa LLM:** Não. Função pura, testada pela suíte de erros (`referencia/src/mp_agent/conversa.py`, função `decidir()`, é a referência).

**Parâmetros por cliente:** Políticas do cliente em `docs/policies/`, tetos em config, se o cliente é regulado (`canal.yaml`).

**Depende de:** Interpretar (trechos e ligações); Investigar (evidência por ponta); estado por assunto; pacote do cliente.

**Regras:** Nunca chama modelo. Nenhuma conduta sai de texto do cliente tratado como ordem.

**Erros previstos:** Estado inconsistente ou versão antiga → turno refeito com o motivo registrado. Lacuna de cobertura → alerta, assunto para a equipe.

**Testes:** SEC-011, SEC-017, SEC-018, ERR-0043 a ERR-0046, TUR-003, TUR-004, TUR-005, TUR-009, TUR-010, CONV-001 a CONV-012.

**Status:** desenhado

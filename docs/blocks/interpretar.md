# Bloco: 2 Interpretar

> Template do framework MP-AI. Copie para `docs/blocks/` do projeto e ajuste ao cliente. O post-it do bloco está em [`fluxo-agente.excalidraw.json`](../architecture/diagrams/fluxo-agente.excalidraw.json).

**Papel:** Dois passos. Traduzir: o extrator transforma a mensagem atual em trechos literais, cada um com o ato e as menções como escritas, sem ver o estado; não julga, não decide, não planeja. Ligar: o código liga cada trecho à expectativa aberta, a um assunto aberto, a um tipo de assunto do pacote ou a nenhum, por âncora literal; o modelo só aponta, numa lista fechada, o que sobrou (marca não conferida). Fronteiras F3 (o que entra), F4 (a tradução) e F4b (a ligação).

**Entra:** Envelope de contexto, validado em código antes da chamada (F3): expectativa aberta apontando para a última fala enviada, assunto ativo existente, lista fechada de alvos montada, schema fechado, teto de tamanho. O extrator recebe só a mensagem atual, a última fala enviada e a expectativa aberta; a agenda e a lista fechada vão à ligação, em código.

**Sai:** Trechos conferidos (F4) e, para cada um, a ligação com alvo e prova: conferida (âncora) ou marca não conferida (F4b).

**Nós ou módulos:**

1. Montar o prompt do extrator (core, versionado); o schema é um só, em toda posição
2. Traduzir: o extrator devolve trechos literais com ato e menções; sem assunto, escopo, próximo passo, resposta ou transferência
3. Verificar a tradução (F4): enums; cada trecho existe literalmente na mensagem e não se sobrepõe; menção dentro do trecho; cobertura (o que sobra é só conectivo); parser vence o modelo. Reprovou no schema → um reparo; trecho inventado → cai; resíduo → pergunta dirigida
4. Ligar, código primeiro (A1 a A5): termo do pacote, opção oferecida (texto, número, ordinal), forma já conferida para o tipo de pergunta, valor do parser, "segue" o trecho anterior
5. O que sobrou vai ao modelo da ligação (A6), que aponta um id da lista fechada ou nenhum; verificar (F4b): alvo na lista, resposta admitida; fora disso, nenhum. Apontamento é marca não conferida: nunca fecha, transfere nem executa
6. Trechos e ligações seguem ao Investigar; nada muda o estado aqui
7. Registro do turno: tradução bruta, verificação, ligações com âncora ou marca, apontamentos do modelo, para replay

**Usa LLM:** Sim, em dois pontos e só neles: o extrator (traduzir) e o modelo da ligação (apontar, só nos trechos que sobraram). Modelo principal e reserva em `config/modelos.yaml`, com versão fixa; prompts em `prompts/extrator/`.

**Parâmetros por cliente:** Pacote do cliente (tipos de assunto com termos e chaves, catálogo de perguntas, dicionário de formas conferidas), parsers por campo, modelo e reserva.

**Depende de:** Carregar Contexto (Entrada); suíte de erros e gold set do extrator.

**Regras:** O extrator não vê o estado e não tem campo de assunto, posição, próximo passo nem transferência. O apontamento do modelo só tem trecho, alvo e resposta. Sem âncora literal, a ligação não move o estado.

**Erros previstos:** Schema inválido → um reparo, depois pergunta dirigida. 429 ou 5xx → nova tentativa e reserva. Trecho inexistente → cai. Alvo fora da lista → ligação vira nenhum. Marca não conferida repetida → alerta.

**Testes:** SEC-001 a SEC-004, ERR-0041 a ERR-0046, TUR-001, TUR-002, CONV-002, CONV-003, CONV-009.

**Status:** desenhado

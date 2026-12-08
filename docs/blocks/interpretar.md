# Bloco: 2 Interpretar

> Template do framework MP-AI. Copie para `docs/blocks/` do projeto e ajuste ao cliente. O post-it do bloco está em [`fluxo-agente.excalidraw.json`](../architecture/diagrams/fluxo-agente.excalidraw.json).

**Papel:** Traduzir a mensagem atual para o vocabulário do código (atos, intenção do enum da posição, campos, correções), com citação literal. Não julga, não decide, não planeja. Fronteiras F3 (o que entra) e F4 (o que sai).

**Entra:** Envelope de contexto, validado em código antes da chamada (F3): posição no enum, pergunta aberta coerente, schema da posição, blocos obrigatórios, teto de tamanho. Contexto de leitura: mensagem atual, última fala do agente, pergunta aberta; sem histórico além disso.

**Sai:** Interpretação validada (contrato de saída N2 ou N3).

**Nós ou módulos:**

1. Montar o prompt do extrator (core, versionado)
2. Caminho determinístico primeiro (sim/não à pergunta aberta, opção numerada, CPF, data, botão); só o que sobra vai ao extrator, que traduz para o schema do estado com citação literal e não decide
3. Verificar a saída (F4): schema e enums da posição; cada trecho existe literalmente na mensagem atual; cada id, código, opção e valor existe no catálogo e é permitido nesta posição; parser vence o modelo
4. Reprovou no schema → um reparo; reprovou em trecho ou catálogo → sem reparo, o elemento cai (`fora_da_lista`) e a máquina esclarece
5. Evento proposto segue à Decisão; nunca muda a posição por si
6. Registro do turno: entrada e saída brutas, para replay

**Usa LLM:** Sim: o extrator. Modelo principal e reserva em `config/modelos.yaml`, com versão fixa; prompt em `prompts/extrator/`.

**Parâmetros por cliente:** Schema por posição, catálogo de intenções, campos e opções (o que o verificador confere), modelo e reserva.

**Depende de:** Carregar Contexto (Entrada); suíte de erros e gold set do extrator.

**Regras:** A saída não tem campo de próximo passo nem de transferir. Sem citação literal, a interpretação não sustenta decisão.

**Erros previstos:** Schema inválido → um reparo, depois esclarecer. 429 ou 5xx → nova tentativa e reserva. Citação inexistente → descartada.

**Testes:** SEC-001 a SEC-004, ERR-0041 a ERR-0046, TUR-002.

**Status:** desenhado

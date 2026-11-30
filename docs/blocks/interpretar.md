# Bloco: 1 Interpretar

> Template do framework MP-AI. Copie para `docs/blocks/` do projeto e ajuste ao cliente. O post-it do bloco está em [`fluxo-agente.excalidraw.json`](../architecture/diagrams/fluxo-agente.excalidraw.json).

**Papel:** Ler a mensagem no contexto e devolver atos, intenção, campos e correções, com citação literal, sem decidir.

**Entra:** Envelope de contexto.

**Sai:** Interpretação validada (contrato de saída N2 ou N3).

**Nós ou módulos:**

1. Montar o prompt do extrator (core, versionado)
2. Caminho determinístico primeiro (sim/não à pergunta aberta, opção numerada, CPF, data, botão); só o que sobra vai ao extrator, que traduz para o schema do estado com citação literal e não decide
3. Validar o schema
4. Conferir cada citação na conversa
5. Falhou → um padrão de reparo
6. Registro do turno: entrada e saída brutas, para replay

**Usa LLM:** Sim: o extrator. Modelo principal e reserva em `config/modelos.yaml`, com versão fixa; prompt em `prompts/extrator/`.

**Parâmetros por cliente:** Schema por estado, catálogo de intenções e campos, modelo e reserva.

**Depende de:** Carregar Contexto (Entrada); suíte de erros e gold set do extrator.

**Regras:** A saída não tem campo de próximo passo nem de transferir. Sem citação literal, a interpretação não sustenta decisão.

**Erros previstos:** Schema inválido → um reparo, depois esclarecer. 429 ou 5xx → nova tentativa e reserva. Citação inexistente → descartada.

**Testes:** SEC-001 a SEC-004, ERR-0041 a ERR-0046, TUR-002.

**Status:** desenhado

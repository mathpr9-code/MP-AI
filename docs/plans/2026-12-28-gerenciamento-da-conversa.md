# Gerenciamento da conversa no framework de IA

Aprovado por Matheus Pereira Ribeiro em 28/12/2026. Decisão: `docs/decisoes/2026-12-28-gerenciamento-da-conversa.md`.
Ponto de partida: commit `049b49e`. Cada fase tem um portão; a seguinte só começa depois dele.

## Fase 1 — Registro

Decisão e plano neste repositório; linha em `docs/pendencias.md`.

## Fase 2 — Núcleo de referência, sem modelo (`referencia/`)

1. `contracts.py`, `decision.py` e `turn_control.py` unificados num modelo de estado só.
2. Estado e registro: conversa, assunto, ponta, expectativa, ligação, registro do turno (só acréscimo).
3. Ligar: âncora literal, lista fechada, F4b, marca não conferida.
4. Investigar: a árvore por assunto, com fonte simulada.
5. `faixas.py` mantido, com os nomes das faixas; `channel.py` mantido.
6. Casos em `referencia/tests/`, todos com a tradução dada (sem chamada de modelo): um assunto; vários assuntos;
   dúvida no meio do assunto ativo; assunto fora do escopo com transferência no fim; lacuna de cobertura; pedido
   amplo; resposta curta por tipo de expectativa; ligação não conferida; mensagem de pessoa e proativa; evento de
   versão antiga; replay do registro.
7. Saída: o rastro do turno no formato da ficha de perguntas (o que foi enviado, o que se esperava, o que chegou,
   onde foi ligado, o que foi marcado e com qual conferência).

**Portão:** o Matheus aprova o comportamento do núcleo.

## Fase 3 — Texto normativo, por blocos (`docs/FRAMEWORK.md` e Notion, no mesmo dia)

Edições pontuais, seção por seção. A seção 3 do README não muda.

### Bloco A — fundação

| Seção | Mudança |
|---|---|
| Máquina de estados: "O caminho do turno" | Entram ligar e a árvore por assunto |
| "1. A posição é um estado, não uma leitura" | Posição por assunto, mais o assunto ativo |
| "2. O estado restringe o extrator" | O estado restringe a ligação; o extrator não vê o estado |
| "3. O que é previsível não passa pelo LLM" | Vira o "código primeiro" da ligação |
| "4. Sei ou não sei é consulta a uma tabela" | Consulta ao pacote do cliente; entra a lacuna de cobertura |
| "Casos obrigatórios na suíte de erros", "Métricas" | Casos e métricas por assunto |
| Decisão por sinais: "O modelo de três faixas", "Responsabilidade por campo" | Nome das faixas; campo da ligação |
| "As fronteiras", "Onde cada fronteira está no documento" | F3 (lista fechada), F4 (trechos e cobertura), F4b (ligação), F5 (versão do estado) |

### Bloco B — as seis etapas

| Etapa | Seção | Mudança |
|---|---|---|
| 1 Entrada | "O turno é um par" | Expectativa no lugar de pergunta aberta; qualquer autor |
| 1 Entrada | "Como o estado volta para o Interpretar" | O que cada passo do Interpretar recebe |
| 1 Entrada | "Carregar Contexto — contrato do componente" | A ficha de perguntas e a lista fechada |
| 1 Entrada | "Registro do turno" | Registro como tabela; sessão e trace |
| 2 Interpretar | "Contrato mínimo de saída (N2)", "Representação completa da interpretação (N3)" | Trechos no lugar de uma intenção |
| 2 Interpretar | "O que o código verifica antes e depois do extrator" | Cobertura dos trechos |
| 2 Interpretar | "Responsabilidades do extrator", "O contexto que o extrator precisa receber" | Reafirma: só traduz, sem estado |
| 2 Interpretar | nova: "Ligar" | Contrato, lista fechada, F4b, marca não conferida |
| 2 Interpretar | "Slices mínimos de teste" | Vários assuntos; ligação |
| 3 Investigar | nova, na abertura: "A árvore por assunto" | A ficha de perguntas do Investigar; lacuna de cobertura |
| 3 Investigar | "Contrato de evidência" | Evidência por ponta, com atributo |
| 3 Investigar | "Dimensões de avaliação de Investigar" | Acerto de situação por assunto |
| 4 Resolver | "Protocolo do redator (narrador)" | Orientação do assunto ativo; fatos ditos |
| 5 Esclarecer | "Tipos de lacuna e conduta", "Política de perguntas" | Catálogo de perguntas; separar da lacuna de cobertura |
| 6 Transferir | "Quando transferir" | Guardas de transição |
| 6 Transferir | "Pacote de handoff", "Contrato completo de handoff" | Assuntos e situação no pacote |

### Bloco C — Etapa 0, controle e evals

| Parte | Seção | Mudança |
|---|---|---|
| Etapa 0 | "Contrato por etapa" | Ficha de perguntas e o que cada etapa entrega à seguinte |
| Etapa 0 | "Desenho do fluxo — passo 0.7b", "Desenho da máquina de estados — passo 0.7b" | Máquina por assunto; catálogo de perguntas |
| Etapa 0 | bloco `respostas.yaml` | Vira o pacote do cliente |
| Etapa 0 | "Regras do framework — uma por etapa", "Detalhe de cada passo", "Mapa de dados", "Gate da Etapa 0" | Entradas novas de 0.6, 0.7b, 0.8 e 0.9; `referencia/AGENTS.md` no mesmo commit |
| Camada de controle | "Contexto por etapa", "Estado", "Alertas iniciais", "Observabilidade" | Estado por assunto; tabela de alertas; agente diário |
| Evals | "Formato do caso", "Taxonomia de falhas", "Suíte de segurança" | Casos de vários assuntos e de ligação |
| Como funciona | "Mapa da arquitetura" | Só o que o mapa precisa refletir |
| Fim do documento | Perguntas em aberto, Fontes | Fontes novas; pendências fechadas |

**Portão:** o Matheus aprova bloco a bloco.

## Fase 4 — Fechamento do texto

`python scripts/dividir_framework.py`, `docs/blocks/`, quadros `.excalidraw.json` pelos scripts, README, `pytest` em
`referencia/`, releitura do `docs/FRAMEWORK.md` inteiro, `docs/historico.md`.

## Fase 5 — Medição

Tradução e ligação por modelo no gold set (passo 0.9), com a mesma conversa repetida; replay de conversas reais fora
do ar, em repositório privado.

## Fase 6 — Fluxos

Fluxo padrão do n8n (Carregar Contexto e gravação do envio como nós próprios), material de regenerar, e só então os
agentes em produção, um a um. Framework Chatbot: vai como pedido ao Matheus.

## Fora deste plano

- Motor único hospedado para vários clientes: decisão de deploy, separada.
- Qualquer mudança em agente em produção antes da Fase 5.

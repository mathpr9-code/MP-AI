# Modelos — comparação, preços e combinações por tipo de fluxo

> Subpágina do [`FRAMEWORK.md`](FRAMEWORK.md). Revisão de 09/12/2026: o framework trabalha com dois modelos de texto, o Claude Haiku 5.5 e o Gemini 3.5 Flash-Lite (decisão em `docs/decisoes/2026-12-09-dois-modelos-de-texto.md`).

> 🧮 Esta página compara os dois modelos de texto, dá o preço de cada um, o custo por papel e as combinações por tipo de fluxo, e resume os modelos de RAG. As skills dizem como cada modelo funciona; esta página diz qual usar onde. Tudo aqui é hipótese até a comparação no gold set do projeto. Preços conferidos em 09/12/2026.

## 1. Como ler esta página

- **Preço** vem da página oficial de cada modelo; onde veio de terceiro, está marcado.
- **Custo por turno** é estimativa com premissas declaradas na seção 4. O número real sai do `usage` da primeira rodada.
- **Características** vêm das skills e dos guias de engenharia de cada provedor, na página de Skills do Notion.
- **Combinações** são pontos de partida para o gold set, não decisão. A decisão vira ADR com o custo por turno medido.
- Modelo fora da dupla só entra com nova decisão do Matheus, skill no padrão e rodada.

| Material | Situação |
| --- | --- |
| Claude Haiku 5.5 | Skill, extrator, redator, guia de engenharia e guia de RAG completos (guias oficiais), sem medição própria além da rodada de 01/12/2026 |
| Gemini 3.5 Flash-Lite | Skill, extrator, redator, guia de engenharia, playbook de fine-tuning e guia de RAG completos (guias oficiais), sem medição própria |
| Comparativo dos dois | Página "Comparativo de provedores", de 09/12/2026 |

## 2. Preços

US$ por milhão de tokens.

| Modelo | Entrada | Leitura de cache | Escrita de cache | Saída | Batch (entrada / saída) | Contexto | Observação |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Claude Haiku 5.5 | 0,10 | 0,01 | 0,125 (5 min) · 0,20 (1 h) | 0,50 | 0,05 / 0,25 | 1M | acima de 100 mil tokens de prompt, tudo 5×; tokenizador conta cerca de 30% mais que o Haiku 4.5; cache mínimo de 512 tokens; cache e Batch se somam |
| Gemini 3.5 Flash-Lite | 0,30 | 0,03 | — | 2,50 | 0,15 / 1,25 | 1M | saída inclui o pensamento; cache mínimo de 2.048 tokens; na Vertex, cache e Batch não se somam |

## 3. Características que pesam na escolha

### 3.1 Pensamento e custo de saída

| Modelo | Como regula | Padrão se não fixar | O que observar |
| --- | --- | --- | --- |
| Claude Haiku 5.5 | `output_config.effort`, pensamento adaptativo | `medium`, pensamento ligado | gasta muitos tokens pensando no mesmo nível (cerca de 162 mil por tarefa no máximo, no teste da Artificial Analysis); fixar o esforço e medir |
| Gemini 3.5 Flash-Lite | `thinking_level` | `minimal` (não garante zero) | com ferramenta, subir para `medium`, senão encerra a ferramenta cedo; enviar `thinking_level` e `thinking_budget` juntos dá erro |

Leitura: **preço por token não é custo por turno.** O Haiku custa um terço do Gemini na entrada e um quinto na saída, mas o que ele gasta pensando entra como saída. Para papel sem raciocínio (classificador, redator), o Haiku sai mais barato; para extrator com raciocínio, medir os tokens dos dois.

### 3.2 Parâmetros, saída estruturada e o caminho da chamada

| Modelo | Temperatura | Prefill | Saída estruturada | Ferramenta | Risco conhecido |
| --- | --- | --- | --- | --- | --- |
| Claude Haiku 5.5 | não se envia; fora do padrão dá 400 | dá 400 | `output_config.format` com JSON schema (até 16 uniões e 24 campos opcionais) | sim; para pensar antes da ferramenta, `tool_choice` automático e o prompt dizendo quando usar | com pensamento desligado, pode pular ferramenta necessária; texto do usuário dentro de `tool_result` pode ser ignorado; pela OpenRouter, a temperatura pode ser ignorada sem aviso |
| Gemini 3.5 Flash-Lite | fica no padrão 1,0; abaixo disso, loop ou queda no raciocínio | descontinuado | `response_schema` | sim | a resposta de cada função precisa devolver o mesmo `id` e `name` da chamada |

O que funciona depende de **como** o código chama o modelo:

| Onde roda | Como chama | Consequência |
| --- | --- | --- |
| n8n | nó OpenRouter ou HTTP | formato Chat Completions; os dois modelos chamam ferramenta e devolvem JSON |
| Serviço próprio, via OpenRouter | HTTP ou SDK apontado para a OpenRouter | uma chave para os dois, fallback entre eles; ligar o roteamento de retenção zero |
| Serviço próprio, direto no provedor | SDK oficial: Anthropic Messages; Google generateContent ou Interactions | todos os recursos (Batch, cache explícito, schema nativo, esforço por chamada); uma chave e um contrato por provedor |
| Nuvem gerenciada | Bedrock, Microsoft Foundry ou Google Cloud para o Haiku; Vertex AI para o Gemini | região e contrato da nuvem; a retenção zero do Gemini só existe na Vertex |

### 3.3 Escrita e tom (para o redator)

| Modelo | O que a documentação diz | Implicação |
| --- | --- | --- |
| Claude Haiku 5.5 | aderência ao system reforçada; `high` quando a regra é crítica | bom quando o cliente tenta contornar regra; medir tom e cópia de frase |
| Gemini 3.5 Flash-Lite | verbosidade baixa por padrão; o tom conversacional precisa ser pedido | conversa bem se o prompt pedir o tom |

### 3.4 Entrada, retenção e onde o dado é processado

| Modelo | Entrada | Retenção zero | Fine-tuning | Onde roda |
| --- | --- | --- | --- | --- |
| Claude Haiku 5.5 | texto, imagem e PDF; sem áudio | por acordo com a Anthropic; Messages, cache e saída estruturada elegíveis; Batch não (apagar o lote depois de lido) | não | Claude API, Bedrock, Google Cloud, Microsoft Foundry, OpenRouter |
| Gemini 3.5 Flash-Lite | texto e imagem; sem áudio | só na Vertex AI: exceção do monitoramento de abuso e cache de dados desligado; a Gemini API paga registra prompts por tempo limitado | SFT na Vertex AI | Gemini API, Vertex AI, OpenRouter |

Os dois processam nos EUA por padrão. Todo provedor e toda rota entram na lista de operadores e de transferência internacional (Matriz de Segurança, seção P).

## 4. Premissas do custo por turno

| Papel | Entrada | Em cache | Saída |
| --- | --- | --- | --- |
| Classificador | 3.000 | 2.800 | 60 |
| Extrator | 6.000 | 5.000 | 400 de JSON + pensamento |
| Redator | 3.000 | 2.500 | 250 |
| Verificador por modelo (opcional) | 2.000 | 1.500 | 100 |

Pensamento do extrator, hipótese: nenhum 0 · baixo 500 · médio 1.500 · alto 3.000 tokens. Nenhum provedor publica esse número; ele sai da medição. Escrita de cache não incluída: com prefixo estável, ela ocorre uma vez por janela de retenção. Taxa da OpenRouter não incluída. No Haiku, os tokens reais por nível tendem a ser maiores que a hipótese (§3.1).

## 5. Custo por papel e por modelo

US$ por turno, chamada normal (no Batch, metade).

| Modelo | Classificador | Extrator sem pensar | Extrator baixo | Extrator médio | Extrator alto | Redator | Verificador |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Claude Haiku 5.5 | 0,00008 | 0,00035 | 0,00060 | 0,00110 | 0,00185 | 0,00020 | 0,00012 |
| Gemini 3.5 Flash-Lite | 0,00029 | 0,00145 | 0,00270 | 0,00520 | 0,00895 | 0,00085 | 0,00044 |

## 6. Combinações por tipo de fluxo

Regras que valem em todas: **verificação é código**; quando houver verificador ou juiz por modelo, ele é da outra família que não a do redator, e é medida em amostra, nunca portão. A coluna "por turno" soma extrator (ou classificador) e redator; o verificador por modelo, quando entrar, soma a parte.

### 6.1 Fluxo leve — triagem, FAQ, poucos campos

O que importa: latência e custo.

| Opção | Classificador | Redator | Por turno | Por 10 mil | Por que funciona |
| --- | --- | --- | --- | --- | --- |
| L1 (partida) | Haiku 5.5, esforço mínimo | Haiku 5.5, esforço mínimo | ~0,00028 | ~2,80 | o mais barato; o redator já foi escolhido no Haiku `low` na rodada de 01/12/2026 |
| L2 | Gemini 3.5 Flash-Lite `minimal` | Haiku 5.5, esforço mínimo | ~0,00049 | ~4,90 | o Gemini como classificador, se ganhar no slice de intenções |

Quando subir: só se o classificador errar por capacidade num slice; antes, revisar as descrições do catálogo, a causa mais comum.

### 6.2 Fluxo médio — coleta de dados, agendamento, 5 a 15 campos

O que importa: o extrator, com correções e respostas curtas lidas contra a pendência.

| Opção | Extrator | Redator | Por turno | Por 10 mil | Por que funciona |
| --- | --- | --- | --- | --- | --- |
| M1 (partida) | Haiku 5.5 `low` | Haiku 5.5, esforço mínimo | ~0,00080 | ~8,00 | esforço baixo cobre correção simples |
| M2 | Gemini 3.5 Flash-Lite `low` | Haiku 5.5, esforço mínimo | ~0,00290 | ~29 | o outro modelo no extrator, se ganhar no slice de correções |

### 6.3 Fluxo pesado — catálogo grande, pedido com vários itens, muitas correções

O que importa: extrator forte e código que confere tudo contra o banco.

| Opção | Extrator | Redator | Por turno | Por 10 mil | Por que funciona |
| --- | --- | --- | --- | --- | --- |
| P1 (partida) | Haiku 5.5 `high` | Haiku 5.5, esforço mínimo | ~0,0021 | ~21 | subir o esforço antes de trocar de modelo; medir os tokens reais em `high` |
| P2 | Gemini 3.5 Flash-Lite `medium` | Haiku 5.5, esforço mínimo | ~0,0054 | ~54 | só com ganho pareado no slice de correções e referências |

Antes de subir de P1 para P2: conferir se o erro é de capacidade ou de catálogo e regra. **Agente de investigação com ferramentas:** os dois chamam ferramenta; no Gemini, `thinking_level` em `medium`; no Haiku, `tool_choice` automático.

### 6.4 Fluxo conversacional — persona forte, venda consultiva, hospitalidade

O código monta o payload e os fatos; o diferencial é como a resposta soa.

| Opção | Extrator | Redator | Por turno | Por 10 mil | Por que funciona |
| --- | --- | --- | --- | --- | --- |
| C1 (partida) | Haiku 5.5 `medium` | Haiku 5.5, esforço mínimo | ~0,0013 | ~13 | persona bem escrita no redator mais barato |
| C2 | Haiku 5.5 `medium` | Gemini 3.5 Flash-Lite, com o tom pedido no prompt | ~0,0020 | ~20 | o Gemini como redator, se ganhar na avaliação cega |

Como medir "soar humano": avaliação cega com pessoas do cliente, sem dizer qual modelo escreveu, mais os critérios binários de sempre (só fatos do ato, nenhuma ação narrada sem confirmação).

### 6.5 Fluxo com imagem ou áudio na Entrada

| Entrada | Candidatos | Por quê |
| --- | --- | --- |
| Foto de produto, comprovante, print | Haiku 5.5 e Gemini 3.5 Flash-Lite | os dois leem imagem; o Haiku também lê PDF |
| Áudio | transcrição dedicada (no Fluxo padrão, `gpt-4o-transcribe`) | nenhum dos dois aceita áudio; a transcrição é peça própria, medida à parte |

Custo de imagem em tokens: conferir no `usage` da primeira chamada; não entra nas tabelas acima.

## 7. Modelos de RAG

Resumo; o detalhe e as regras estão em "Modelos de embedding e reranker", na seção 3 Investigar do framework. Preços por milhão de tokens de entrada.

| Peça | Candidatos | Preço | Observação |
| --- | --- | --- | --- |
| Embedding | `text-embedding-3-small` (OpenAI) | 0,02 | o mais barato |
| Embedding | `text-embedding-3-large` (OpenAI) | 0,13 | melhor fora do inglês (MIRACL, terceiro) |
| Embedding | `gemini-embedding-001` (Google) | 0,15 (0,075 no Batch) | `task_type` assimétrico; normalizar abaixo de 3.072 dimensões |
| Embedding | `voyage-4` (Voyage AI) | 0,06 (terceiro) | indicada pela Anthropic |
| Reranker | Cohere Rerank 4 Pro e 4 Fast; Rerank 5 Pro e 5 Fast | por busca | favorito; medir o 5 contra o 4 |
| Reranker | Voyage `rerank-2.5` e `rerank-2.5-lite` | 0,05 e 0,02 (terceiro) | aceitam instrução de relevância |
| Reranker | Vertex AI Ranking | página do Google | ecossistema Google |

## 8. Regras de combinação

1. Começar pela opção de partida de cada fluxo; subir só com ganho pareado no slice que importa, registrado em ADR com o custo por turno medido.
2. Antes de trocar de modelo, subir o esforço de pensamento no mesmo modelo e medir.
3. Verificador ou juiz por modelo sempre da outra família que não a do redator.
4. Esforço sempre explícito: o padrão do Haiku pensa em todo turno.
5. Antes de trocar de modelo por qualidade, conferir se o erro é de orientação (descrição de catálogo, regra mal escrita). Outro modelo não corrige orientação.
6. Nó com ferramenta: confirmar o formato da chamada no caminho escolhido para o projeto.
7. Rota nova (provedor direto, OpenRouter, nuvem): retenção e lista de operadores antes do primeiro teste com dado real.
8. Cada combinação testada vira uma linha no gold set, com custo, latência e acerto por slice.

## 9. Pendências desta página

- [ ] Medir tokens de pensamento por nível nos dois modelos no gold set e trocar a hipótese da seção 4 pelo medido.
- [ ] Rodar as opções de partida de cada fluxo num cliente real e registrar custo e acerto.
- [ ] Conferir na página oficial o preço do Cohere Rerank 5 e da Voyage.

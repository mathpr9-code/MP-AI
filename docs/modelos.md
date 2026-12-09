# Modelos — comparação, preços e combinações por tipo de fluxo

> Subpágina do [`FRAMEWORK.md`](FRAMEWORK.md), exportada do Notion em 30/11/2026 (conteúdo conferido em 12/11/2026).

> 🧮 Esta página é a parte do framework que compara os modelos, dá o preço de cada um e propõe combinações por tipo de fluxo. As skills dizem como cada modelo funciona; esta página diz qual usar onde. Tudo aqui é hipótese até a comparação no gold set do projeto, mas hipótese apoiada em documento oficial e nas características lidas ao escrever as skills. Preços e dados conferidos em 12/11/2026.

## 1. Como ler esta página

- **Preço** vem da página oficial de cada modelo; onde veio de terceiro, está marcado.
- **Custo por turno** é estimativa com premissas declaradas na seção 4. O número real sai do `usage` da primeira rodada.
- **Características** vêm das skills. Quando a skill do modelo ainda não está no padrão completo, a linha diz.
- **Combinações** são pontos de partida para o gold set, não decisão. A decisão vira ADR com o custo por turno medido.

Situação das skills que alimentam esta página:

| Skill | Padrão | Confiança das características aqui |
| --- | --- | --- |
| GPT 6 Luna | completo (referência) | alta, com medição na Nexfar |
| GPT 6.1 Terra | completo | alta (doc oficial), sem medição própria |
| Haiku 5.5 | completo | alta (guia oficial de prompting), sem medição própria |
| Claude Sonnet 5.5 | completo | alta (guia oficial), sem medição própria |
| Qwen3.8 Flash | completo | média: doc oficial de capacidades; comportamento de raciocínio vem de testes no Qwen3.8 Max |
| GPT 6.1 Sol | completo | alta (doc oficial) |
| Gemini 3.8 Flash, 3.6 Flash, 3.5 Flash-Lite | completo | alta (guias oficiais "What's new"); preço de cache inferido do padrão da família |
| Grok 4.3 | completo | média: página oficial do modelo; sem guia de prompting |
| DeepSeek V4.1 Flash | completo | alta para pensamento e JSON (doc oficial); preço por resumo de terceiros |
| Kimi K2.6 | completo | média: cartão oficial do modelo; plataforma não aberta |

## 2. Preços

US$ por milhão de tokens.

| Modelo | Entrada | Leitura de cache | Escrita de cache | Saída | Contexto | Observação de preço |
| --- | --- | --- | --- | --- | --- | --- |
| GPT 6 Luna | 0,10 | 0,01 | 0,125 (30 min) | 0,50 | 1,05M | acima de 272K de entrada: 2× entrada e 1,5× saída |
| Haiku 5.5 | 0,10 | 0,01 | 0,125 (5 min) · 0,20 (1 h) | 0,50 | 1M | acima de 100K de prompt: tudo 5×; tokenizador conta ~30% mais que o 4.5 |
| Qwen3.8 Flash (escopo US ou EU) | 0,15 | 0,016 | 0,20 (explícito) | 0,47 | 1M | escopo Global: 0,113 / 0,382, sem garantia de região |
| Gemini 3.5 Flash-Lite | 0,30 | 0,03 (terceiro) | — | 2,50 | 1M | saída inclui o pensamento |
| Grok 4.3 / 4.20 | 1,25 | 0,20 | — | 2,50 | 1M | a partir de 200K de prompt: tudo 2× no pedido inteiro; Batch −20%; effort padrão `low` |
| GPT 6.1 Terra | 1,00 | 0,05 | 1,25 (30 min) · 2,50 (12 h) | 5,00 | 1,05M | acima de 272K: 2× e 1,5×; Batch e Flex −50% |
| Gemini 3.8 Flash | 0,75 → 1,50 | 0,075 → ~0,15 | — | 3,75 → 7,50 | 1M | preço introdutório até 31/12/2026; o Gemini 3.7 Flash (13/08/2026) tem o mesmo preço introdutório |
| Gemini 3.6 Flash | 1,50 | 0,15 (terceiro) | — | 7,50 | 1M | saída inclui o pensamento |
| GPT 6.1 Sol | 2,00 | 0,10 | 2,50 (30 min) | 10,00 | 1,05M | sem effort `none` |
| Claude Sonnet 5.5 | 2,00 | 0,20 | 2,50 (5 min) · 4 (1 h) | 10,00 | 1M | effort padrão `high`; Batch −50% |
| DeepSeek V4.1 Flash | 0,15 → 0,30 | 0,003 → 0,006 | sem custo (automático) | 0,60 → 1,20 | 1M | fora do pico → no pico; saída até 384K; processamento na China (API oficial) |
| Kimi K2.6 | 0,95 | 0,16 | — | 4,00 | 262K | Batch a 60% do preço; pesos abertos |

## 3. Características que pesam na escolha

O que cada skill revelou e que muda onde o modelo serve.

### 3.1 Raciocínio e custo de saída

| Modelo | Pode rodar sem pensar? | Padrão se não fixar | Gasto de tokens observado |
| --- | --- | --- | --- |
| GPT 6 Luna | sim, `none` | `medium` | ~50 mil tokens por tarefa da Artificial Analysis no máximo |
| GPT 6.1 Terra | sim, `none` | `medium` | — |
| GPT 6.1 Sol | não; mínimo `low` | `medium` | — |
| Haiku 5.5 | sim, pensamento `disabled` até `high` | `medium`, pensamento ligado | ~162 mil por tarefa no máximo, 3× o Luna ao mesmo preço de saída |
| Sonnet 5.5 | quase: `between_tools` | `high` | ~193 mil por tarefa no máximo; custo varia 18× entre efforts |
| Qwen3.8 Flash | sim, desligando o raciocínio | ligado (família) | no Max, JSON com raciocínio: 4.066 tokens e 100 s; sem: 154 e 4,7 s |
| Gemini 3.8 Flash | não tem `minimal`; mínimo `low` | `medium` | gasta mais tokens por desenho, segundo o Google |
| Gemini 3.6 Flash | `thinking_level` baixo | `medium` | menos verboso que o 3.5 |
| Gemini 3.5 Flash-Lite | sim, `minimal` é o padrão (não garante zero) | `minimal` | com ferramenta, subir para `medium`, senão encerra a ferramenta cedo |
| Grok 4.3 | sim, `none` | `low` | — |
| DeepSeek V4.1 Flash | sim, `thinking: disabled` | ligado, `high` | `medium` não existe de verdade: vira `high` |
| Kimi K2.6 | sim, modo instantâneo | ligado | temperatura obrigatória por modo: 1,0 com pensamento, 0,6 sem |

Leitura: **mesmo preço por token não é mesmo custo por turno.** Luna e Haiku 5.5 custam o mesmo por token, mas o Haiku gasta mais tokens pensando no mesmo nível. Para papel sem raciocínio (classificador, redator), os dois se equivalem em custo; para extrator com raciocínio, medir os tokens.

### 3.2 Ferramentas, saída estruturada e o caminho da chamada

O que funciona em cada modelo depende de **como** o código chama o modelo, não da ferramenta que orquestra. Onde o agente roda é decisão do projeto, tomada na Fase 1 (peça "Onde roda" do quadro e seção 3.9 do Framework de Plataformas): n8n, ou um serviço próprio numa VPS (DigitalOcean, com API, webhook, fila e Redis no mesmo servidor), ou uma nuvem (AWS, Azure, Google Cloud). Esta tabela mostra só a consequência de cada caminho para os modelos.

| Onde roda | Como chama o modelo | Formato da chamada | Consequência |
| --- | --- | --- | --- |
| n8n | nó OpenAI ou OpenRouter | Chat Completions | as restrições da tabela abaixo valem integralmente |
| Serviço próprio na VPS, via OpenRouter | HTTP ou SDK apontado para o OpenRouter | Chat Completions; o OpenRouter também oferece uma API no formato Responses [verificar se ela libera ferramenta no Terra e no Sol] | mesma tabela abaixo; vantagem: vários modelos com uma chave e fallback entre provedores |
| Serviço próprio na VPS, direto no provedor | SDK oficial de cada provedor | OpenAI: Responses · Anthropic: Messages · Google: generateContent ou Interactions · DeepSeek, Moonshot, xAI: compatível com OpenAI | todos os recursos do modelo (ferramenta no Terra e no Sol, schema nativo do Gemini, effort por mensagem no Haiku); custo: uma chave, um contrato e um tratamento de erro por provedor |
| Nuvem gerenciada | Bedrock, Google Cloud, Azure | formato da nuvem | região e contrato da nuvem; nem todo modelo está em toda nuvem (Terra: Bedrock e Google Cloud; Haiku e Sonnet: Bedrock e Google Cloud) |

Combinação comum: o OpenRouter para a maioria dos nós e o provedor direto só no nó que precisa de um recurso que o OpenRouter não entrega, como ferramenta no Terra ou no Sol.

Restrições de cada modelo no formato Chat Completions (n8n e OpenRouter):

| Modelo | Ferramenta no Chat Completions | Saída estruturada | Risco conhecido |
| --- | --- | --- | --- |
| GPT 6 Luna | só com effort `none` | json_schema strict | 3 a 5 de cada 100 chamadas no `none` trazem uma mensagem a mais junto do JSON; ler o primeiro JSON válido |
| GPT 6.1 Terra | **não**; só Responses API (o OpenRouter diz que aceita: testar) | json_schema strict | nó com ferramenta copiado do Luna quebra |
| GPT 6.1 Sol | não; só Responses | json_schema strict | — |
| Haiku 5.5 | sim | json_schema | com pensamento desligado, pode pular ferramenta necessária; texto do usuário dentro de `tool_result` pode ser ignorado; `temperature`, `top_p`, `top_k` fora do padrão e prefill dão 400 (pela OpenRouter, a temperatura pode ser ignorada sem aviso) |
| Sonnet 5.5 | sim, mas forçar ferramenta dá erro | json_schema | JSON com raciocínio em `low` e `medium` às vezes sai sem pensar; `max_tokens` com JSON válido é falha; parâmetros de amostragem e prefill dão 400 |
| Qwen3.8 Flash | sim | json_schema (doc do modelo) | doc geral diz que modo de raciocínio não suporta JSON; desligar o raciocínio |
| Gemini 3.x | sim | schema | a resposta de cada função precisa devolver o mesmo `id` e `name` da chamada; enviar `thinking_level` e `thinking_budget` juntos dá erro; sampling e prefill descontinuados (prefill já dá 400) |
| Grok 4.3 | sim | json_schema | prompt a partir de 200K dobra o preço do pedido inteiro |
| DeepSeek V4.1 Flash | sim; com pensamento, devolver o `reasoning_content` sempre (senão 400) | só `json_object`, sem schema estrito | JSON não reconhecido volta como conteúdo em branco com `stop` |
| Kimi K2.6 | sim, formato OpenAI | a verificar no K2.6 | temperatura errada para o modo derruba a qualidade |

### 3.3 Escrita e tom (para o redator)

| Modelo | O que a documentação diz da escrita | Implicação |
| --- | --- | --- |
| GPT 6 Luna | segue o texto ao pé da letra; o anúncio diz respostas um pouco mais curtas | bom para redator com fatos prontos e persona bem escrita |
| GPT 6.1 Terra | posicionado para "escrita clara e natural" a partir de material fornecido; a família tende a listas e Markdown | candidato natural a redator mais conversacional; exigir texto puro |
| Gemini 3.6 Flash | verbosidade baixa por padrão; para tom conversacional, pedir explicitamente | conversa bem só se o prompt pedir o tom |
| Haiku 5.5 | aderência ao system reforçada com texto oficial; `high` quando a regra é crítica | bom quando o cliente tenta contornar regra |
| Sonnet 5.5 | sem orientação específica de tom; forte em raciocínio | teto de redator; caro para turno |
| Qwen3.8 Flash | sem guia; modelo multilíngue com treino forte em chinês e inglês | exigir português no prompt e validar a língua |

### 3.4 Alucinação e erro factual

| Modelo | Dado | Fonte |
| --- | --- | --- |
| Haiku 5.5 | alucinação ~40% no teste da Artificial Analysis | independente |
| GPT 6 Luna | alucinação ~77% no mesmo teste; erra menos porque se abstém mais | independente |
| GPT 6.1 Terra | erro factual 16,7% no effort baixo e 4,3% no máximo, em prompts feitos para induzir erro | OpenAI |

Leitura: nenhum modelo da faixa barata ou intermediária pode afirmar fato fora do ato. O framework já garante isso no código (fatos autorizados + validador); esses números são o motivo.

### 3.5 Latência medida

| Modelo | Latência | Fonte |
| --- | --- | --- |
| GPT 6 Luna (`none`) | 1,3 a 1,9 s por chamada | medido na Nexfar |
| Qwen3.8 Flash | p50 1,78 s, 52 tok/s | OpenRouter |
| GPT 6.1 Terra | p50 2,4 s, 61 tok/s; TTFT ~1,8 s | OpenRouter, Artificial Analysis |
| Haiku 5.5 | o mais rápido em tokens por segundo que a Artificial Analysis testou | independente |
| Luna Pro, Terra Pro | dezenas de segundos | OpenRouter |

### 3.6 Onde o dado é processado

| Provedor | Região |
| --- | --- |
| OpenAI, Anthropic, Google | EUA por padrão; opções de UE conforme o produto |
| Alibaba (Qwen) | escolher escopo US (Virginia) ou EU (Frankfurt); Global e China fora do padrão com dado pessoal |
| DeepSeek, Moonshot (API direta) | China; só pesos abertos hospedados nos EUA entram com dado pessoal |

Todo provedor novo entra na lista de operadores e de transferência internacional (Matriz de Segurança, seção P).

## 4. Premissas do custo por turno

| Papel | Entrada | Em cache | Saída |
| --- | --- | --- | --- |
| Classificador | 3.000 | 2.800 | 60 |
| Extrator | 6.000 | 5.000 | 400 de JSON + raciocínio |
| Redator | 3.000 | 2.500 | 250 |
| Verificador | 2.000 | 1.500 | 100 |

Raciocínio do extrator, hipótese: `none` 0 · `low` 500 · `medium` 1.500 · `high` 3.000 tokens. Nenhum provedor publica esse número; ele sai da medição. Escrita de cache não incluída: com prefixo estável, ela ocorre uma vez por janela de retenção. Taxa do OpenRouter não incluída.

## 5. Custo por papel e por modelo

US$ por turno.

| Modelo | Classificador | Extrator `none` | Extrator `low` | Extrator `medium` | Extrator `high` | Redator | Verificador |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GPT 6 Luna | 0,00008 | 0,00035 | 0,00060 | 0,00110 | 0,00185 | 0,00020 | 0,00012 |
| Haiku 5.5 | 0,00008 | 0,00035 | 0,00060 | 0,00110 | 0,00185 | 0,00020 | 0,00012 |
| Qwen3.8 Flash (US/EU) | 0,00010 | 0,00042 | 0,00065 | 0,00112 | 0,00183 | 0,00023 | 0,00015 |
| Gemini 3.5 Flash-Lite | 0,00029 | 0,00145 | 0,00270 | 0,00520 | 0,00895 | 0,00085 | 0,00044 |
| Grok 4.3 | 0,00096 | 0,00325 | 0,00450 | 0,00700 | 0,01075 | 0,00175 | 0,00118 |
| GPT 6.1 Terra | 0,00064 | 0,00325 | 0,00575 | 0,01075 | 0,01825 | 0,00187 | 0,00108 |
| Gemini 3.8 Flash (até 31/12) | 0,00059 | — | 0,00450 | 0,00825 | 0,01388 | 0,00150 | 0,00086 |
| Gemini 3.8 Flash (2027) | 0,00117 | — | 0,00900 | 0,01650 | 0,02775 | 0,00300 | 0,00172 |
| Gemini 3.6 Flash | 0,00117 | 0,00525 | 0,00900 | 0,01650 | 0,02775 | 0,00300 | 0,00172 |
| GPT 6.1 Sol | 0,00128 | — | 0,01150 | 0,02150 | 0,03650 | 0,00375 | 0,00215 |
| Claude Sonnet 5.5 | 0,00156 | 0,00700 | 0,01200 | 0,02200 | 0,03700 | 0,00400 | 0,00230 |

— = o modelo não roda sem pensar. No Haiku, os tokens reais por nível tendem a ser maiores que a hipótese (§3.1); no Sonnet, "none" corresponde a `between_tools`.

## 6. Combinações por tipo de fluxo

Regra que vale em todas: **o verificador é de família diferente da do redator**, para não julgar a própria família.

### 6.1 Fluxo leve — triagem, FAQ, poucos campos

Característica do fluxo: poucas intenções, catálogo fechado, resposta com fatos prontos. O que importa: latência e custo.

| Opção | Classificador | Redator | Verificador | Por turno | Por 10 mil | Por que funciona |
| --- | --- | --- | --- | --- | --- | --- |
| L1 (partida) | Luna `none` | Luna `none` | Haiku 5.5 `low` | ~0,00039 | ~3,90 | já medido na Nexfar; Luna segue o catálogo ao pé da letra |
| L2 | Qwen3.8 Flash, raciocínio desligado | Luna `none` | Haiku 5.5 `low` | ~0,00042 | ~4,20 | alternativa de outra família no classificador; exige escopo US/EU |

Quando subir: só se o classificador errar por capacidade num slice; antes, revisar as descrições do catálogo, que é a causa mais comum de erro no `none`.

### 6.2 Fluxo médio — coleta de dados, agendamento, 5 a 15 campos

Característica: extração com correções e respostas curtas lidas contra a pendência. O que importa: o extrator.

| Opção | Extrator | Redator | Verificador | Por turno | Por 10 mil | Por que funciona |
| --- | --- | --- | --- | --- | --- | --- |
| M1 (partida) | Luna `low` | Luna `none` | Haiku 5.5 `low` | ~0,00091 | ~9,10 | mesma família já em uso; effort baixo cobre correção simples |
| M2 | Haiku 5.5 `medium` | Luna `none` | Haiku 5.5 `low` | ~0,00142 | ~14,20 | Haiku alucina menos no teste independente; aderência ao system reforçada |
| M3 | Qwen3.8 Flash, raciocínio desligado | Luna `none` | Haiku 5.5 `low` | ~0,00073 | ~7,30 | o mais barato; precisa provar a aderência ao schema e o português |

### 6.3 Fluxo pesado — catálogo grande, pedido com vários itens, muitas correções (ex.: Duoro)

Característica: referências a itens anteriores, quantidades, trocas, catálogo com nomes parecidos. O que importa: extrator forte e código que confere tudo contra o banco.

| Opção | Classificador | Extrator | Redator | Verificador | Por turno | Por 10 mil | Por que funciona |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P1 (partida) | Luna `none` | Haiku 5.5 `high` | Luna `none` | Haiku 5.5 `low` | ~0,0022 | ~22 | o mais forte da faixa barata; medir tokens reais do Haiku em `high` |
| P2 | Luna `none` | GPT 6.1 Terra `low` | Luna `none` | Haiku 5.5 `low` | ~0,0061 | ~61 | faixa intermediária; lê foto de produto se o fluxo tiver imagem |
| P3 | Luna `none` | Gemini 3.8 Flash `low` | Luna `none` | Haiku 5.5 `low` | ~0,0049 até 31/12 · ~0,0094 em 2027 | ~49 · ~94 | o mais capaz da linha Flash; orçar pelo preço de 2027 |

Quando subir de P1 para P2 ou P3: só com ganho pareado no slice de correções e referências que pague cerca de 3× o custo por turno. Antes de subir, conferir se o erro é de capacidade ou de catálogo e regra.

**Agente de investigação com ferramentas** (consulta de estoque, preço, pedido): no formato Chat Completions (n8n ou OpenRouter), Haiku 5.5, Gemini, Qwen, Grok, DeepSeek e Kimi chamam ferramenta normalmente; o Luna só com `none`; o Terra e o Sol só pela Responses API, ou seja, direto na OpenAI a partir de serviço próprio, ou pela API de formato Responses do OpenRouter depois de testada (§3.2).

### 6.4 Fluxo conversacional — persona forte, venda consultiva, hospitalidade

Característica: o código monta o payload e os fatos; o diferencial é como a resposta soa. O que importa: o redator.

| Opção | Extrator | Redator | Verificador | Por turno | Por 10 mil | Por que funciona |
| --- | --- | --- | --- | --- | --- | --- |
| C1 (partida) | Haiku 5.5 `medium` | Luna `none` | Haiku 5.5 `low` | ~0,0014 | ~14 | Luna com persona bem escrita; o mais barato |
| C2 | Haiku 5.5 `medium` | GPT 6.1 Terra `none` | Haiku 5.5 `low` | ~0,0031 | ~31 | o Terra é posicionado para escrita natural; o candidato mais forte a "soar humano" na faixa intermediária |
| C3 | Haiku 5.5 `medium` | Gemini 3.6 Flash `low` | Haiku 5.5 `low` | ~0,0065 | ~65 | conversa bem se o tom for pedido; padrão seco |
| C4 (teto) | Haiku 5.5 `medium` | Sonnet 5.5 `between_tools` | Luna `none` | ~0,0052 | ~52 | só se C2 não atingir a barra; verificador sai da família Anthropic |

Como medir "soar humano": avaliação cega com pessoas do cliente, sem dizer qual modelo escreveu, mais os critérios binários de sempre (só fatos do ato, nenhuma ação narrada sem confirmação).

### 6.5 Fluxo com imagem, áudio ou vídeo na Entrada

| Entrada | Candidato de partida | Alternativa | Por quê |
| --- | --- | --- | --- |
| Foto de produto, comprovante, print | GPT 6.1 Terra `low` | Gemini 3.6 Flash | o Terra foi feito para "combinar fotos de produto com catálogo" |
| Vídeo curto | Qwen3.8 Flash | Gemini 3.6 Flash | Luna e Terra não aceitam vídeo |
| Áudio | Qwen3.8 Omni Flash (a testar) | transcrição dedicada | mesmo preço do Qwen3.8 Flash; skill a escrever |

Custo de imagem e vídeo em tokens: conferir no `usage` da primeira chamada; não entra nas tabelas acima.

## 7. Regras de combinação

1. Começar pela opção de partida de cada fluxo; subir só com ganho pareado no slice que importa, registrado em ADR com o custo por turno medido.
2. Verificador sempre de família diferente da do redator.
3. Effort sempre explícito; o padrão de quase todos os modelos pensa em todo turno.
4. Antes de trocar de modelo por qualidade, conferir se o erro é de orientação (descrição de catálogo, regra mal escrita). Modelo mais caro não corrige orientação.
5. Nó com ferramenta: confirmar o formato da chamada (Chat Completions, Responses ou nativo do provedor) no caminho escolhido para o projeto antes de escolher o modelo.
6. Provedor novo: região e lista de operadores antes do primeiro teste com dado real.
7. Cada combinação testada vira uma linha no gold set, com custo, latência e acerto por slice.

## 8. Pendências desta página

- [x] Skills Gemini 3.8 Flash, 3.6 Flash, 3.5 Flash-Lite e GPT 6.1 Sol refeitas; Grok 4.3, DeepSeek V4.1 Flash e Kimi K2.6 escritas (12/11/2026).
- [ ] Decidir se o Gemini 3.7 Flash entra como skill e como linha de comparação.
- [ ] Conferir na página oficial o preço de cache de 2027 do Gemini 3.8 Flash e o cache do 3.6 e do 3.5 Flash-Lite.
- [ ] Medir tokens de raciocínio por nível no gold set e trocar a hipótese da seção 4 pelo medido.
- [ ] Rodar as opções de partida de cada fluxo num cliente real e registrar custo e acerto.

> Parte do [framework MP-AI](../../README.md). Gerada de [`docs/FRAMEWORK.md`](../FRAMEWORK.md), o documento único: edite lá, não aqui.

# Perguntas em aberto

- [ ] Qual issue tracker o setup usa por padrão nos projetos de agente: GitHub, Linear ou arquivos locais?
- [ ] Na primeira rodada, qual dos dois modelos (Haiku 5.5 ou Gemini 3.5 Flash-Lite) fica com cada papel, em que esforço de pensamento e por qual rota (API direta ou OpenRouter)?
- [ ] Qual embedding e qual reranker ganham a primeira medição da busca, e em que dimensão?
- [ ] A cada revisão, conferir se os nós do Fluxo padrão documentados em "Desenho do fluxo — passo 0.7b" continuam iguais aos do n8n.
- [ ] Subir o primeiro agente em serviço próprio na App Platform e medir custo e latência antes de comparar com Azure Container Apps. (Regra de hospedagem registrada em "Deploy" em 23/11/2026.)
- [ ] Modelo de cláusula para o contrato com o cliente sobre dado hospedado em Nova York (a DigitalOcean não tem região na América do Sul).
- [ ] Classificar os últimos 50 erros de produção pela tabela "Diagnóstico por camada", para medir quanto é do extrator e quanto é de entrada e de contexto.
- [ ] Gerenciamento da conversa por assuntos (revisão de 28/12/2026): medir a tradução e a ligação por modelo no gold set, com a mesma conversa repetida; fazer o replay de conversas reais pelo núcleo sem modelo, fora do ar; só depois levar o desenho ao Fluxo padrão do n8n, ao material de regenerar e aos agentes em produção, um a um (plano em `docs/plans/2026-12-28-gerenciamento-da-conversa.md`).
- [ ] Definir o responsável e o canal da fila de revisão da tabela de alertas em cada cliente.
- [ ] Montar o mapa de cobertura do conhecimento no cliente piloto.
- [ ] Nos clientes com histórico longo, garimpar as conversas: mapa de tipos de assunto, gold set real, banco de falas e índice de exemplos recuperados por situação.
- [ ] Rodar a construção conversacional completa em um cliente piloto e ajustar as dez etapas com o que aparecer.
- [ ] Aprovar como ADR a "Stack padrão MP" proposta em "Stack — fichas por família".
- [ ] Adotar Grafana + OpenLIT junto do Langfuse agora, ou só quando houver mais de um servidor?
- [ ] Calibrar os limiares de "Alertas iniciais" com duas semanas de dados por cliente.
- [ ] Qual janela de buffer e qual teto são usados hoje, por cliente?
- [ ] Onde fica o arquivo-fonte do canvas e como ele aparece no Notion: embed, imagem exportada ou link?
- [ ] Quais são os casos de tolerância zero e os alvos numéricos de cada portão, por cliente?
- [ ] A Biblioteca Técnica pode ser apagada, agora que o conteúdo útil foi migrado?
- [ ] As skills próprias (`agent-project-bootstrap`, `plan-project`, `context-pruning`) já existem em algum repositório, ou precisam ser escritas?
- [ ] Quais clientes atuais estão em API oficial e quais em espelhamento? A DeskRio expõe o envio de template e o sinal de "digitando" pela API?
- [ ] Algum cliente atual é regulado pelo Executivo federal ou oferece serviço financeiro (plano de saúde, financeira, telefonia)? Se sim, revisar o desenho contra o Decreto 13.135/2026.
- [ ] Prazos de retenção padrão e cláusula de eliminação para o contrato, revisados por advogado.
- [ ] Qual teto de custo diário por cliente?

# Fontes

Abertas na revisão de 30/12/2026 (modelo de dados, Investigar que responde com o que tem, auditoria antes do go-live, árvore do projeto, mudança de plano e framework no projeto), consultadas em 30/12/2026. O que cada fonte confirma, o que ajusta e o que não foi adotado está em `docs/decisoes/2026-12-30-base-documentada-arvore-e-mudanca-de-plano.md`:

- [Designing Data-Intensive Applications, parte III](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781491903063/part03.html), Kleppmann — sistema de registro e dado derivado; cada fato em um lugar
- [Data Ownership in Government](https://www.gov.uk/government/publications/essential-shared-data-assets-and-data-ownership-in-government/data-ownership-in-government-html), governo do Reino Unido, e [information owner](https://csrc.nist.gov/glossary/term/information_owner), NIST — dono e responsável pelo dado. O DAMA-DMBOK é pago e não foi lido
- [Views](https://www.postgresql.org/docs/18/tutorial-views.html) e [Constraints](https://www.postgresql.org/docs/18/ddl-constraints.html), PostgreSQL — a leitura da IA por visão e o dado válido cobrado pelo banco
- [Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents), Anthropic, e [arXiv 2311.07509](https://arxiv.org/abs/2311.07509), Sequeda e outros — a IA lê por contrato, não pelas tabelas
- [Add data tests to your DAG](https://docs.getdbt.com/docs/build/data-tests) e [Semantic Layer vs. Text-to-SQL: 2026 Benchmark Update](https://docs.getdbt.com/blog/semantic-layer-vs-text-to-sql-2026), dbt Labs (fornecedor) — teste de dado e leitura por camada
- [Evolutionary Database Design](https://www.martinfowler.com/articles/evodb.html), Fowler e Sadalage — banco que muda por migração versionada
- [Datasets](https://langfuse.com/docs/evaluation/experiments/datasets) e [Golden dataset evaluation](https://langfuse.com/resources/engineering/golden-dataset-evaluation), Langfuse — teste com conversas reais e registro da rodada
- [SP 800-218 (SSDF 1.1)](https://doi.org/10.6028/NIST.SP.800-218), NIST, práticas PO.3, PO.4, PW.4, PW.7 e PW.8, e [IR 8397](https://nvlpubs.nist.gov/nistpubs/ir/2021/NIST.IR.8397.pdf) — verificação com critério escrito e evidência guardada antes de publicar. Inventário de componentes e proveniência (PS.3) não foram adotados
- [Good Integration Practices](https://docs.pytest.org/en/stable/explanation/goodpractices.html) e [Configuration](https://docs.pytest.org/en/latest/customize.html), pytest; [src layout vs flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/), PyPA; [venv](https://docs.python.org/3/library/venv.html), Python — a árvore do projeto
- [What is semantic caching?](https://redis.io/blog/what-is-semantic-caching/), Redis (fornecedor); [Use Azure Managed Redis as a semantic cache](https://learn.microsoft.com/en-us/azure/redis/tutorial-semantic-cache), Microsoft; [AGENTCOST02-BP03](https://docs.aws.amazon.com/wellarchitected/latest/agentic-ai-lens/agentcost02-bp03.html), AWS — cache de resposta: risco do cache por semelhança, separação por cliente e versão, o que não guardar, invalidação
- [How to install Linux on Windows with WSL](https://learn.microsoft.com/en-us/windows/wsl/install), Microsoft — o Linux como ambiente de trabalho em máquina Windows
- [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents), Anthropic, e [Memory](https://code.claude.com/docs/en/memory), Claude Code — instrução é contexto finito, trava é hook, framework sob demanda
- [Documenting Architecture Decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions), Nygard; [Architecture Decision Record](https://www.martinfowler.com/bliki/ArchitectureDecisionRecord.html), Fowler; [Spec Kit: Spec Persistence Models](https://github.github.com/spec-kit/concepts/spec-persistence.html), GitHub — decisão e plano substituídos, não editados

Abertas na revisão de 28/12/2026 (gerenciamento da conversa por assuntos: ligação conferida, árvore do Investigar, expectativa e catálogo de perguntas, transições com guarda), consultadas em 27 e 28/12/2026:

- [Event Sourcing](https://martinfowler.com/eaaDev/EventSourcing.html), Fowler — toda mudança de estado como sequência de eventos; o registro do turno só de acréscimo e o replay
- [12-Factor Agents](https://github.com/humanlayer/12-factor-agents), HumanLayer — fator 8 (o fluxo de controle é do código) e fator 12 (o turno como função de estado e evento)
- [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), Anthropic — o contexto é recurso finito; o Carregar Contexto monta só o que o turno precisa
- [Dialogue understanding](https://rasa.com/docs/learn/concepts/dialogue-understanding/) e [Command generator](https://rasa.com/docs/pro/customize/command-generator), Rasa CALM — o modelo só emite comandos sobre fluxos e slots que existem; a lista fechada de alvos
- [Multi-tasking and Collaborative Activities in Dialogue Systems](https://aclanthology.org/W02-0216/), Lemon et al., SIGDIAL 2002 — árvore de atividades com situação por nó; a fala é tipada antes e anexada por código
- [ATOD](https://arxiv.org/abs/2601.11854), Zhang et al., 2026 — registro por objetivo com situação e dependência; métricas de detecção de objetivo e acurácia de situação
- [Issue-based dialogue management](https://people.ict.usc.edu/~traum/Papers/is2000.pdf), Larsson e Traum, 2000 — pilha de perguntas em aberto; a resposta só entra se for relevante à pergunta do topo
- [RavenClaw](https://www.isca-archive.org/eurospeech_2003/bohus03_eurospeech.pdf), Bohus e Rudnicky, 2003 — agenda de expectativas; lógica do domínio separada do motor
- [Are Large Language Models All You Need for Task-Oriented Dialogue?](https://arxiv.org/abs/2304.06556), Hudeček e Dušek, SIGDIAL 2023 — modelo pronto não sustenta o estado sozinho; com o estado entregue, conduz bem
- [FnCTOD](https://arxiv.org/abs/2402.10466), Li et al., ACL 2024 — esquema fixo como contrato entre modelos diferentes
- [Langfuse — Data model](https://langfuse.com/docs/observability/data-model.md), [Scores data model](https://langfuse.com/docs/evaluation/scores/data-model.md), [Prompt version control](https://langfuse.com/docs/prompt-management/features/prompt-version-control.md), [Caching](https://langfuse.com/docs/prompt-management/features/caching.md), [LLM-as-a-Judge](https://langfuse.com/docs/evaluation/evaluation-methods/llm-as-a-judge.md), [n8n node](https://langfuse.com/docs/prompt-management/features/n8n-node.md) e [n8n integration](https://langfuse.com/integrations/no-code/n8n.md), por trechos — base da seção "Implementação do Langfuse" (Langfuse Cloud obrigatório, decisão de 28/12/2026)

Abertas na revisão de 15/12/2026 (hospitalidade conversacional), a partir da pesquisa "a anfitriã que conversa" de 14/12/2026 (página de Skills do Notion, com as marcas de fonte primária e secundária de cada achado), consultadas em 14/12/2026:

- [Learn about conversation](https://developers.google.com/assistant/conversation-design/learn-about-conversation), [Language](https://developers.google.com/assistant/conversation-design/language), [Confirmations](https://developers.google.com/assistant/conversation-design/confirmations), [Acknowledgements](https://developers.google.com/assistant/conversation-design/acknowledgements) e [Create a persona](https://developers.google.com/assistant/conversation-design/create-a-persona), Google — princípio cooperativo, uma pergunta por vez, confirmação implícita, variar a fala, persona que não engana
- [tom de voz e percepção da marca](https://www.nngroup.com/articles/tone-voice-users/) (2016), [Two Types of Chatbots](https://www.nngroup.com/articles/chatbots/) e [AI chatbots design guidelines](https://www.nngroup.com/articles/ai-chatbots-design-guidelines/) (2026), Nielsen Norman Group — tom conversacional moderado, saída para humano, sugestão que não volta ao que o usuário dispensou
- [WhatsApp Business Policy](https://whatsappbusiness.com/pt-br/policy/) e [formatação de mensagens](https://faq.whatsapp.com/539178204879377), Meta — caminho claro para humano; listas nativas
- [Lei 15.263/2025, art. 5º](https://www.planalto.gov.br/ccivil_03/_Ato2023-2026/2025/Lei/L15263.htm) — linguagem simples: o mais importante primeiro, frases curtas, listas quando couber
- [Humanizing chatbots](https://pure.psu.edu/en/publications/humanizing-chatbots-the-effects-of-visual-identity-and-conversati/), Go e Sundar, 2019 — a troca encadeada compensa a falta de pistas humanas (resumo)
- [Should machines express sympathy and empathy?](https://pure.psu.edu/en/publications/should-machines-express-sympathy-and-empathy-experiments-with-a-h/), Liu e Sundar, 2018 (resumo); [Touch your heart: a tone-aware chatbot for customer care](https://arxiv.org/abs/1803.02952), Hu et al., CHI 2018 — tons que aumentam e reduzem a frustração
- [Blame the bot](https://ora.ox.ac.uk/objects/uuid:73d46bba-35d1-465c-be00-aa6f4f4ccb84), Crolic et al., Journal of Marketing, 2022 — com o cliente irritado, o agente humanizado piora a satisfação (resumo)
- [Frontiers: Machines vs. humans](https://ideas.repec.org/a/inm/ormksc/v38y2019i6p937-947.html), Luo et al., 2019 — revelar o bot tem custo (resumo); [The dark side of a smiley](https://pure.uva.nl/ws/files/30232658/1948550617720269.pdf), Glikson et al., 2018 — emoji em primeiro contato profissional (resumo)
- [Ritz-Carlton Gold Standards](https://ritzcarltonleadershipcenter.com/about-us/about-us-foundations-of-our-brand/); Will Guidara ao [Boston Hospitality Review](https://www.bu.edu/bhr/2023/10/23/the-pursuit-of-hospitality-needs-to-be-unreasonable) (2023); Danny Meyer a [Tim Ferriss](https://tim.blog/2023/04/10/danny-meyer-transcript/) (2023) — hospitalidade como o que a pessoa sente, ser visto, coletar pontos
- [Costa, 2016](https://repositorio.ufc.br/ri/bitstream/riufc/27927/1/2016_art_rmscosta.pdf), Revista de Letras (UFC) — "o senhor" marca distância e varia com o público (corpus regional)
- [Judging LLM-as-a-judge](https://arxiv.org/abs/2306.05685), Zheng et al., 2023 — viés de posição e de prolixidade do juiz

Abertas na revisão de 09/12/2026 (dois modelos de texto, modelos de RAG, fine-tuning só no Gemini), consultadas em 09/12/2026:

- [Gemini 3.5 Flash-Lite](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/gemini/3-5-flash-lite), [Batch API](https://ai.google.dev/gemini-api/docs/batch-mode), [Batch na Vertex](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/multimodal/batch-prediction-gemini), [Otimização](https://ai.google.dev/gemini-api/docs/optimization), [Retenção zero na Gemini API](https://ai.google.dev/gemini-api/docs/zdr), [Retenção zero na Vertex](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/data-governance) e [Controles de segurança por modelo](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/security-controls), Google — documentação oficial
- [Batch processing](https://platform.claude.com/docs/en/build-with-claude/batch-processing), [Apagar um lote](https://platform.claude.com/docs/en/api/messages/batches/delete), [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching), [Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs), [API e retenção de dados](https://platform.claude.com/docs/en/manage-claude/api-and-data-retention) e [Embeddings](https://platform.claude.com/docs/en/build-with-claude/embeddings), Anthropic — documentação oficial
- [Contextual retrieval](https://www.anthropic.com/engineering/contextual-retrieval), Anthropic — 49% menos buscas falhas com embeddings e BM25 contextuais, 67% com reranking
- [Fim do Claude 3 Haiku com fine-tuning na Bedrock](https://aws.amazon.com/blogs/machine-learning/fine-tune-anthropics-claude-3-haiku-in-amazon-bedrock-to-boost-model-accuracy-and-quality), AWS — a única rota de fine-tuning de modelo Anthropic que existia
- [Voyage — preços](http://docs.voyageai.com/docs/pricing) e [Cohere Rerank 4](https://docs.oracle.com/en-us/iaas/Content/generative-ai/cohere-rerank-4-0.htm) — documentação de fornecedor
- Preços por terceiros: [Haiku 5.5](https://ppc.land/anthropic-haiku-5-5-costs-90-less-than-4-5-for-prompts-to-100-000-tokens/) e [Gemini 3.5 Flash-Lite](https://artificialanalysis.ai/models/gemini-3-5-flash-lite)

Abertas na revisão de 09/12/2026 (temperatura e requisição nos modelos atuais, saída codificada para o destino), consultadas em 09/12/2026:

- [Claude Haiku 5.5 migration guide](https://platform.claude.com/docs/en/models/haiku-5-5/migration-guide), Anthropic — omitir `temperature`, `top_p` e `top_k` e guiar pelo prompt; valor fora do padrão, `top_k` ou os dois juntos dão 400; prefill dá 400; `tool_choice` automático para o modelo pensar antes da ferramenta
- [Claude Sonnet 5.5 migration guide](https://platform.claude.com/docs/en/models/sonnet-5-5/migration-guide), Anthropic — cinco configurações que dão 400: orçamento de thinking, parâmetros de amostragem, prefill, ferramenta forçada e thinking desligado
- [Gemini 3 developer guide](https://ai.google.dev/gemini-api/docs/gemini-3) e [Gemini 3 prompting guide](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/start/gemini-3-prompting-guide), Google — temperatura no padrão 1,0; abaixo disso, loop ou queda de desempenho no raciocínio; `thinking_level` padrão `high`
- [Model migration: Claude Sonnet 5](https://openrouter.ai/docs/cookbook/evaluate-and-optimize/model-migrations/sonnet-5.md), OpenRouter — `temperature`, `top_p` e `top_k` deixam de ser suportados e são ignorados
- [LLM05:2025 Improper Output Handling](https://genai.owasp.org/llmrisk/llm052025-improper-output-handling/), OWASP — codificação da saída conforme o destino (HTML, SQL) e consulta parametrizada; hoje LLM10:2026

Abertas na revisão de 04/12/2026 (decisão por sinais, travas, stack Python):

- [Non-Determinism of "Deterministic" LLM Settings](https://arxiv.org/abs/2408.04667), Atil et al., 2024 — variação de saída em dez execuções idênticas com temperatura zero; métricas de acordo TARa@N e TARr@N; a instabilidade vem do servidor compartilhado
- [Can LLMs Express Their Uncertainty?](https://arxiv.org/abs/2306.13063), Xiong et al., ICLR 2024 — confiança verbalizada é superestimada e imita o jeito humano; consistência e sinais externos funcionam melhor
- [BenchCLAMP](https://arxiv.org/abs/2206.10668), Roy et al., NeurIPS 2023 — modelos pré-treinados ficam competitivos em semantic parsing quando a saída é restrita a representações válidas
- [Grammar-Constrained Decoding for Structured NLP Tasks without Finetuning](https://arxiv.org/abs/2305.13971), Geng et al., 2023 — decodificação restrita supera modelos sem restrição e modelos ajustados
- [Selective Classification for Deep Neural Networks](https://arxiv.org/abs/1705.08500), Geifman e El-Yaniv, NeurIPS 2017 — rejeitar o que for preciso para garantir o risco escolhido, com cobertura máxima
- [A Gentle Introduction to Conformal Prediction](https://arxiv.org/abs/2107.07511), Angelopoulos e Bates, 2021 — limiar calibrado num conjunto de calibração, válido para qualquer modelo, com código em Python
- [Claude Code — hooks](https://docs.anthropic.com/en/docs/claude-code/hooks) e [guia de hooks](https://code.claude.com/docs/en/hooks-guide), Anthropic — `PreToolUse` com código de saída 2 bloqueia a chamada; outros códigos não bloqueiam
- [Memória do Claude Code: CLAUDE.md, imports, `.claude/rules/` e AGENTS.md](https://code.claude.com/docs/en/memory), Anthropic, consultada em 08/12/2026 — menos de 200 linhas por arquivo; imports carregam junto e não reduzem o custo, até quatro saltos; regras com `paths:` só carregam com os arquivos que casam; o Claude Code lê o `AGENTS.md` direto só sem `CLAUDE.md` e não em todas as sessões, por isso o `AGENTS.md` entra por `@AGENTS.md`; `/doctor prompt-audit` confere os arquivos de instrução (conferida de novo em 09/12/2026)
- [Give Claude context: CLAUDE.md and better prompts](https://support.claude.com/en/articles/14553240-give-claude-context-claude-md-and-better-prompts.md), Anthropic — arquivo curto e denso, abaixo de cerca de 200 linhas; carregado em toda requisição
- [Bandit](https://github.com/PyCQA/bandit), PyCQA — análise estática de segurança para Python, com hook de pre-commit oficial

Abertas na revisão de 02/12/2026 (fronteiras de verificação, extrator como tradutor):

- [OWASP Top 10 for LLM Applications 2026](https://genai.owasp.org/) — LLM10:2026 Improper Output Handling (saída do modelo que chega a outro componente sem validação) e LLM03:2026 Excessive Agency (modelo com poder de agir sem supervisão); lista 2026 confirmada em [Real Python](https://realpython.com/ref/ai-coding-glossary/owasp-llm-top-10/) e [Invicti](https://www.invicti.com/blog/web-security/owasp-llm-top-10-2026-whats-new); a edição 2025 dizia o mesmo em LLM05 e LLM06 ([genai.owasp.org/llmrisk/llm05](https://genai.owasp.org/llmrisk/llm05))
- [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), Anthropic, 2024 — checagens programáticas ("gate") entre passos; tarefas menores por chamada; fluxos com código predefinido antes de agentes
- [A practical guide to building agents](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf), OpenAI, 2025 — guardrails como defesa em camadas, começando por regras determinísticas; validação de saída
- [Introducing Structured Outputs in the API](https://openai.com/index/introducing-structured-outputs-in-the-api/), OpenAI, 2024, e a documentação de Structured Outputs — o schema garante a forma; regras de negócio que o schema não expressa são validadas no código
- [Defeating Nondeterminism in LLM Inference](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/), Thinking Machines Lab (Horace He), 2025 — a inferência em produção varia com a carga do servidor (falta de invariância ao lote), mesmo com temperatura zero
- [How Many Instructions Can LLMs Follow at Once? (IFScale)](https://arxiv.org/abs/2507.11538), Jaroslawicz et al., NeurIPS 2025 — a precisão cai com a densidade de instruções; modelos menores caem antes; viés para as primeiras instruções
- [LLMs Get Lost In Multi-Turn Conversation](https://arxiv.org/abs/2505.06120), Laban et al., ICLR 2026 (melhor artigo) — queda média de 39% em conversas de vários turnos; o modelo que erra cedo não se recupera
- [Defeating Prompt Injections by Design (CaMeL)](https://arxiv.org/abs/2503.18813), Debenedetti et al., Google DeepMind, 2025 — fluxo de controle e de dados extraído para código; dado não confiável nunca altera o fluxo; capacidades por dado
- [12-Factor Agents](https://github.com/humanlayer/12-factor-agents), HumanLayer (Dex Horthy), 2025 — fator 1 (língua natural vira chamada estruturada), fator 8 (o código é dono do fluxo de controle), fator 12 (agente como redutor sem estado)
- [The Shift from Models to Compound AI Systems](https://bair.berkeley.edu/blog/2024/02/18/compound-ai-systems/), Zaharia et al., Berkeley AI Research, 2024 — controle e confiança vêm do sistema composto, não do modelo
- [NIST AI 600-1 — Generative AI Profile](https://doi.org/10.6028/NIST.AI.600-1), NIST, 2024 — confabulação como risco próprio da IA generativa; medir e tratar no sistema

Abertas na revisão de 26/11/2026 (contexto e extrator, construção conversacional, Etapa 0):

- [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), Anthropic, 2025 — publicação técnica de fornecedor
- [LLMs Get Lost In Multi-Turn Conversation](https://arxiv.org/abs/2505.06120), Laban et al., ICLR 2026 — artigo revisado por pares; tarefas de geração, não de atendimento
- [Rasa — Conversation patterns](https://rasa.com/docs/learn/concepts/conversation-patterns/) — documentação de fornecedor
- [Google — Conversation design](https://developers.google.com/assistant/conversation-design/learn-about-conversation) — guia de fornecedor, escrito para assistentes de voz
- [SynTOD](https://arxiv.org/abs/2404.14772), Samarinas et al., 2024, e [Simulating User Diversity](https://arxiv.org/abs/2502.12813), Ahmad et al., 2025 — preprints
- [τ-bench](https://arxiv.org/abs/2406.12045), Yao et al., ICLR 2025 — benchmark com usuário simulado

Abertas na revisão de 23/11/2026 (ciclo de vida, stack, deploy, monitoramento e otimização):

- [LangChain — Middleware](https://docs.langchain.com/oss/python/langchain/middleware), [Prebuilt middleware](https://docs.langchain.com/oss/python/langchain/middleware/built-in.md) e [Guardrails](https://docs.langchain.com/oss/python/langchain/guardrails.md) — documentação oficial
- [Microsoft Agent Framework — Overview](https://learn.microsoft.com/agent-framework/overview/) — documentação oficial; [Agent Framework 1.0](https://visualstudiomagazine.com/articles/2026/04/06/microsoft-ships-production-ready-agent-framework-1-0-for-net-and-python.aspx) — imprensa técnica
- [CrewAI — Introduction](https://docs.crewai.com/en/introduction.md), [Tasks](https://docs.crewai.com/en/concepts/tasks) e [Memory](https://docs.crewai.com/concepts/memory) — documentação oficial
- [LlamaIndex Framework](https://developers.llamaindex.ai/python/framework/) — documentação oficial
- [NeMo Guardrails — Rail types](https://docs.nvidia.com/nemo/guardrails/about-nemo-guardrails-library/rail-types.md) e [GuardrailsAI integration](https://docs.nvidia.com/nemo/guardrails/latest/configure-guardrails/guardrail-catalog/third-party/guardrails-ai) — documentação oficial
- [Azure AI Content Safety](https://azure.microsoft.com/en-us/products/cognitive-services/content-safety) — página de produto
- [Pinecone — Understanding cost](https://docs.pinecone.io/guides/manage-cost/understanding-cost.md) e [Object limits](https://docs.pinecone.io/reference/api/database-limits/object-limits.md) — documentação oficial
- [n8n — Simple Memory](https://docs.n8n.io/integrations/builtin/cluster-nodes/sub-nodes/n8n-nodes-langchain.memorybufferwindow) e [Redis Chat Memory](https://docs.n8n.io/integrations/builtin/cluster-nodes/sub-nodes/n8n-nodes-langchain.memoryredischat) — documentação oficial
- [DigitalOcean — App Platform Pricing](https://docs.digitalocean.com/products/app-platform/details/pricing), [Managed Databases](https://www.digitalocean.com/pricing/managed-databases), [Vector Databases](https://docs.digitalocean.com/products/vector-databases/details/pricing/) e [AI Platform](https://docs.digitalocean.com/products/ai-platform/reference/) — documentação oficial
- [Azure Container Apps](https://azure.microsoft.com/products/container-apps/), [Container Apps — Pricing](https://azure.microsoft.com/pricing/details/container-apps/), [Hosted agents](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents) e [Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/overview) — documentação oficial
- [AWS App Runner — availability change](https://docs.aws.amazon.com/apprunner/latest/dg/apprunner-availability-change.html), [Amazon Bedrock Guardrails](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-components.html), [Amazon Bedrock AgentCore](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/what-is-bedrock-agentcore.html), [AgentCore em São Paulo](https://aws.amazon.com/about-aws/whats-new/2026/05/agentcore-sao-paulo-region/) e [AgentCore — regiões](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agentcore-regions.html) — documentação oficial
- [TestSprite — MCP Server](https://docs.testsprite.com/mcp/getting-started/overview) e [site](https://www.testsprite.com/) — documentação de fornecedor
- [promptfoo](https://github.com/promptfoo/promptfoo) e [anúncio da OpenAI](https://openai.com/index/openai-to-acquire-promptfoo/) — repositório e comunicado oficial
- [Langfuse — Pricing](https://langfuse.com/pricing), [LangSmith — Pricing](https://www.langchain.com/pricing) e [Arize Phoenix](https://arize.com/docs/phoenix) — páginas oficiais
- [Langfuse — Docs](https://langfuse.com/docs) e [A/B testing](https://langfuse.com/docs/prompt-management/features/a-b-testing) — documentação oficial
- [Grafana AI Observability](https://grafana.com/docs/grafana-cloud/observe-and-act/monitor-applications/ai-observability/introduction.md) — documentação oficial
- [Google Cloud — real-world gen AI use cases](https://cloud.google.com/transform/101-real-world-generative-ai-use-cases-from-industry-leaders) — catálogo de fornecedor

Abertas nesta revisão:

- [Task-Oriented Dialogue with In-Context Learning](https://arxiv.org/abs/2402.12234), Bocklisch et al., 2024 — preprint de fornecedor (Rasa)
- [Let Me Speak Freely?](https://arxiv.org/abs/2408.02442), Tam et al., 2024 — preprint
- [Introducing Contextual Retrieval](https://www.anthropic.com/research/contextual-retrieval), Anthropic, 2024 — publicação técnica de fornecedor
- [RAG vs. GraphRAG: A Systematic Evaluation](https://arxiv.org/abs/2502.11371v2), Han et al., 2025 — preprint
- [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents), Anthropic, 2026
- [A statistical approach to model evaluations](https://www.anthropic.com/research/statistical-approach-to-model-evals), Anthropic, 2024
- [AI-Skills-for-Real-Engineeres](https://github.com/mathpr9-code/AI-Skills-for-Real-Engineeres) — repositório (fork dos exercícios do curso)
- [mattpocock/skills](https://github.com/mattpocock/skills) e [catálogo de skills do AI Hero](https://www.aihero.dev/skills-catalog) — instalação e setup das skills
- [Rasa — Dialogue understanding](https://rasa.com/docs/learn/concepts/dialogue-understanding) — documentação de produto
- OWASP Top 10 for Agentic Applications 2026 (OWASP GenAI Security Project, 9/12/2025) — [página oficial do recurso](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/) aberta em 12/11/2026 (título, data, autoria e link de download confirmados); o PDF bloqueia acesso automatizado, então o conteúdo dos dez riscos vem de resumos de terceiros coerentes entre si
- [OWASP MCP Top 10](https://owasp.org/projects/mcp-top-10) — página oficial do projeto, lida na íntegra em 12/11/2026
- [OWASP GenAI LLM Top 10 2026](https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/) — página oficial aberta (edição de 3/8/2026 confirmada); lista dos dez itens por resumos coerentes entre si

Documentação oficial de construção de agentes, observabilidade e evals, consultada nesta revisão:

- [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) — Anthropic
- [Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents) — Anthropic
- [A practical guide to building agents](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf) — OpenAI, lido na íntegra
- [Runtimes, frameworks, and harnesses](https://docs.langchain.com/oss/python/concepts/products.md) — LangChain, lido na íntegra
- [LangGraph — Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts.md), lido na íntegra; [Persistence](https://docs.langchain.com/oss/python/langgraph/persistence) e [Durable execution](https://docs.langchain.com/oss/python/durable-execution), por trechos
- [LangChain — Multi-agent](https://docs.langchain.com/oss/python/langchain/multi-agent/index), por trechos
- [Índice da documentação LangChain/LangGraph em Python](https://docs.langchain.com/_llms/agent-development-lifecycle/build/python.txt) — mapa de todas as páginas oficiais
- [LangSmith — Evaluation concepts](https://docs.langchain.com/langsmith/evaluation-concepts) e [alinhamento de juiz](https://docs.langchain.com/langsmith/improve-judge-evaluator-feedback.md), por trechos
- [Langfuse — Docs](https://langfuse.com/docs), [Tracing](https://langfuse.com/academy/tracing.md) e [Clarifications](https://langfuse.com/resources/engineering/clarifications.md), por trechos

"Por trechos" quer dizer que li partes da página devolvidas pela busca, não a página inteira.

Pesquisa e documentação que sustentam os catálogos, herdadas da v2.1 e não reabertas nesta revisão:

Interpretar e extração estruturada

- [Dual Slot Selector via Local Reliability Verification for DST](https://aclanthology.org/2021.acl-long.12/) — ACL 2021
- [Beyond the Granularity: Multi-Perspective Dialogue Collaborative Selection for DST](https://aclanthology.org/2022.acl-long.165/) — ACL 2022
- [LLMs as Zero-shot Dialogue State Tracker through Function Calling](https://aclanthology.org/2024.acl-long.471/) — ACL 2024
- [S3-DST](https://aclanthology.org/2024.findings-acl.891/) — Findings ACL 2024
- [Beyond Single-User Dialogue](https://aclanthology.org/2025.findings-emnlp.1090/) — Findings EMNLP 2025
- [From Schema to State](https://aclanthology.org/2025.emnlp-main.85/) — EMNLP 2025
- [SchemaRAG](https://aclanthology.org/2026.acl-industry.78/) — ACL 2026 Industry Track
- [The Validity–Fidelity Gap](https://aclanthology.org/2026.findings-aacl.107/) — Findings AACL 2026

Contexto e memória

- [Effective Context Engineering for AI Agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) — Anthropic, 2025
- [LiveCtx](https://link.springer.com/article/10.1007/s10791-026-10807-5) — 2026
- [ProgMem](https://aclanthology.org/2026.findings-aacl.120/) — Findings AACL 2026
- [TSHMem](https://aclanthology.org/2026.emnlp-main.1034/) — EMNLP 2026
- [UTILMEM](https://aclanthology.org/2026.emnlp-main.1639/) — EMNLP 2026

Esclarecimento

- [Asking the Right Question at the Right Time](https://aclanthology.org/2024.eacl-long.16/) — EACL 2024
- [CLAMBER](https://aclanthology.org/2024.acl-long.578/) — ACL 2024
- [Modeling Future Conversation Turns to Teach LLMs to Ask Clarifying Questions](https://proceedings.iclr.cc/paper_files/paper/2025/hash/97e2df4bb8b2f1913657344a693166a2-Abstract-Conference.html) — ICLR 2025
- [ProductAgent](https://aclanthology.org/2025.emnlp-industry.25/) — EMNLP 2025 Industry Track

Investigação

- [Corrective Retrieval Augmented Generation](https://arxiv.org/abs/2401.15884) — preprint, 2024
- [Self-RAG](https://openreview.net/forum?id=hSyW5go0v8) — ICLR 2024
- [Microsoft GraphRAG — Query Engine](https://microsoft.github.io/graphrag/query/overview/) — documentação

Orquestração, avaliação e operação

- [LangGraph — Workflows and Agents](https://github.com/langchain-ai/docs/blob/main/src/oss/langgraph/workflows-agents.mdx) e [Interrupts](https://langchain-ai.github.io/langgraph/concepts/breakpoints/)
- [Haystack — Choosing Between Pipelines and Agents](https://docs.haystack.deepset.ai/docs/choosing-between-pipelines-and-agents)
- [DSPy — Optimizers](https://github.com/stanfordnlp/dspy/blob/main/docs/docs/learn/optimization/optimizers.md)
- [OpenAI — Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs) e [Function Calling](https://developers.openai.com/api/docs/guides/function-calling)
- [Ragas — Metrics](https://docs.ragas.io/en/latest/concepts/metrics/available_metrics/)
- [OpenTelemetry — GenAI Semantic Conventions](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-spans.md)

Segurança, herdadas da Biblioteca Técnica

- [OWASP MCP Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/MCP_Security_Cheat_Sheet.html)
- [OWASP AI Agent Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html)
- [MCP Security Best Practices](https://modelcontextprotocol.io/specification/draft/basic/security_best_practices)
- [n8n — Securing n8n](https://docs.n8n.io/hosting/securing/overview/)

Abertas na revisão de 30/11/2026 (canal, regras externas, confiabilidade, segurança e retenção)

- [WhatsApp Business Platform — envio de mensagens e janela de atendimento](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages) — Meta
- [Mudança de preço de 1/10/2026 para mensagens de serviço](https://www.courier.com/blog/whatsapp-pricing-changes-october-2026) — Courier, com o mesmo conteúdo em [Wati](https://support.wati.io/en/articles/16954666-whatsapp-business-platform-api-pricing-changes-service-messages-and-click-to-message-ads)
- [WhatsApp proíbe chatbots de uso geral a partir de 15/01/2026](https://techcrunch.com/2025/10/18/whatssapp-changes-its-terms-to-bar-general-purpose-chatbots-from-its-platform) — TechCrunch
- [Decreto nº 13.135, de 9 de outubro de 2026](https://www.planalto.gov.br/ccivil_03/_Ato2023-2026/2026/decreto/d13135.htm) — Planalto; leitura de apoio em [Teletime](https://teletime.com.br/13/10/2026/decreto-atendimento/)
- [Safer and more transparent AI (AI Act, art. 50, desde 2/8/2026)](https://commission.europa.eu/news-and-media/news/safer-and-more-transparent-ai-2026-08-02_en) — Comissão Europeia
- OWASP Top 10 for LLM Applications 2026 (LLM08 Hidden Context Exposure, LLM06 Unbounded Consumption), lido em resumos coerentes entre si: [Invicti](https://www.invicti.com/blog/web-security/owasp-llm-top-10-2026-whats-new) e [Cloud Security Alliance](https://cloudsecurityalliance.org/articles/the-owasp-top-10-for-llm-applications-2026-what-changed-and-why-it-matters); a numeração 2025 (LLM07, LLM10) em [OWASP GenAI](https://genai.owasp.org/llmrisk/llm07-system-prompt-leakage/)
- [OpenRouter — Model Fallbacks](https://openrouter.ai/docs/guides/routing/model-fallbacks) e [Reliability & Automatic Failover](https://openrouter.ai/blog/insights/reliability-failover/)
- [LGPD — Lei nº 13.709/2018](https://www2.camara.leg.br/legin/fed/lei/2018/lei-13709-14-agosto-2018-787077-normaatualizada-pl.html), art. 15 e 16

Setup do repositório, herdadas da v2.1

- [Steering Claude Code](https://claude.com/blog/steering-claude-code-skills-hooks-rules-subagents-and-more) e [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) — Anthropic

Como ler: artigo em anais revisados é fonte primária do método e dos resultados relatados; preprint é evidência ainda não revisada; documentação oficial confirma como a ferramenta funciona, não que ela supera outra.

Nenhum número de benchmark é promessa para um cliente. Cada um veio dos dados, modelos e métricas dos próprios autores.

# Origem do conteúdo

| Parte deste documento | Veio de |
| --- | --- |
| Estrutura por cinco etapas, catálogos I, INV, RES, ESC, TR, descoberta, arquivos do repositório | Framework v2.1 |
| Procedimento do canvas e gate da Etapa 0 | Canvas — Template Mestre, com o quadro de peças móveis no lugar do [draw.io](http://draw.io) estático |
| Níveis N1 a N3, teste de fronteira, alavancas, escada de Investigar, contexto por etapa, ciclo e estatística de evals, matriz e encaixes | Revisão de 11/11/2026 |
| Entrada como etapa própria e turno numerado de 1 a 6; seção 3 do README reescrita com camada de decisão, camada de controle e tratamento de erros | Revisão de 08/12/2026 |
| Modelo de dados como passo da Etapa 0, Investigar que responde com o que tem, Esclarecer para contexto que muda a resposta, replay e auditoria obrigatórios, árvore do projeto única e plano que muda por substituição | Revisão de 30/12/2026, com as fontes na seção "Fontes" |
| Protocolo do redator, protocolo de entrega, contrato de ação, eventos de estado, envelope de contexto, taxonomia de falhas | Biblioteca Técnica v1.9, seções 5.3, 5.4, 8, 13.1, 26 e 27, condensadas |
| Conduta conversacional, política de menus, persona, exemplos de comportamento, ficha de versões | Biblioteca Técnica v1.9, seções 3, 4 e 16 |
| Segurança e limites de confiança | Biblioteca Técnica v1.9, seção 29, quase integral |
| Setup de skills e mapa de dados da Etapa 0 | Revisão de 11/11/2026, com a documentação do mattpocock/skills |

Ficou de fora, de propósito:

| Conteúdo da Biblioteca | Motivo |
| --- | --- |
| Seções 5.2, 33, 34 e 35 | Duplicam o que a v2.1 já reescreveu (extrator, catálogo de padrões, ciclo e descoberta) |
| Seções 1.3 e 24 | São o mesmo texto repetido dentro da própria Biblioteca |
| Seções 11 e 19 (status de produtos OpenAI, janela OpenAI) | Datadas; pertencem a uma nota operacional, não ao framework |
| Seções 17, 18, 21 e 22 (flywheel, roadmap, definition of done, arquitetura de referência v1.6) | Planejamento da plataforma e versão antiga da arquitetura |
| Seções 9, 10 e 12 (dados de treino, fine-tuning, multi-provider) | Resumidas em uma linha cada (I9, alavanca 6); detalhe só quando houver projeto de treino |
| Seções 6, 7 e 30 (observabilidade, evals, evaluation engine) | Reescritas nas seções de controle e evals deste documento |
| Seções 13.3, 14, 15, 20, 23, 28, 31 e 32 (estrutura de dados, repositório, migração, perguntas, fontes de provedor, governança de fatos, implementação de referência, ADR) | Já cobertas pela Etapa 0, pelo contrato de evidência e pelos contratos de controle, ou específicas de uma implementação anterior |

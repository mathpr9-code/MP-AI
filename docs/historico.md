# Histórico

Mudanças concluídas no framework, com data e commit. Tirado do `git log` em 08/12/2026; daqui em diante, cada
mudança entra aqui no mesmo commit.

| Data | Commit | O que mudou |
|---|---|---|
| 23/11/2026 | `eb92429` | MP AI Platform: framework and reference implementation |
| 23/11/2026 | `5fe4799` | Versão em português com o framework completo |
| 23/11/2026 | `cc09e6a` | README: remove números de produção |
| 23/11/2026 | `4e604a3` | README: link para a Matriz de Segurança no Framework de Plataformas |
| 23/11/2026 | `09aa721` | Canvas com quem faz o quê por etapa; classe de risco no lugar de P/M/G |
| 23/11/2026 | `9994bb5` | Entrada: o LLM converte áudio e imagem em texto, sem decidir |
| 30/11/2026 | `b4a7215` | Framework v3 (30/11): export completo, canal e regras externas, licença e README |
| 30/11/2026 | `dbee880` | Segurança: numeração OWASP LLM 2026 (LLM08 contexto oculto, LLM06 consumo) |
| 30/11/2026 | `f860a73` | Quadros de 30/11: canvas do agente atualizado, fluxo em blocos e READMEs de bloco |
| 30/11/2026 | `c0b7715` | Licença CC BY 4.0 com o texto oficial em LICENSE, para todo o repositório |
| 30/11/2026 | `15001df` | README reescrito em linha de raciocínio: problema, ideia, funcionamento, Etapa 0 passo a passo, fases e operação |
| 30/11/2026 | `fd4f13c` | README: o problema e a ideia central descritos pelo framework (desenho, decisão em código, ciclo de erro por camada) |
| 30/11/2026 | `5ae6936` | Etapa 0: regra de identidade dos commits no CLAUDE.md, e CLAUDE.md deste repositório |
| 30/11/2026 | `f73ca54` | Controle do turno: responder ao que foi perguntado, e só a isso |
| 30/11/2026 | `267324e` | Posição na conversa passa a ser do código: máquina de estados |
| 30/11/2026 | `b24bdfd` | Etapa 0 passa a desenhar a máquina de estados |
| 30/11/2026 | `6e355b2` | Canvas aponta para o desenho da máquina de estados |
| 30/11/2026 | `61fa6fc` | Regra de commits: co-autoria do agente se mantém |
| 02/12/2026 | `799953b` | Orientação ao redator, medir antes de escolher e gold set com procedimento |
| 02/12/2026 | `8b740c2` | Fronteiras de verificação: toda saída de modelo é verificada em código |
| 03/12/2026 | `6ac674f` | Regra de commits: só o nome do autor, sem co-autoria |
| 04/12/2026 | `d0bc1f9` | Decisão por sinais, travas T1 a T5 e stack Python obrigatória |
| 04/12/2026 | `65231be` | README: bloco de abertura para quem lê em 30 segundos |
| 04/12/2026 | `cb948dd` | README: tira a tabela de validação do topo |
| 08/12/2026 | `9248df2` | Seis etapas do turno: Entrada como etapa própria; seção 3 do README reescrita (decisão, camada de controle, tratamento de erros) |
| 08/12/2026 | `f6e7c9c` | Etapas do turno numeradas de 1 a 6: Entrada passa a ser a etapa 1 |
| 08/12/2026 | `651e642` | Quadros do fluxo e do canvas com as seis etapas numeradas; PNGs regenerados |
| 08/12/2026 | `1371cfe` | Instruções do agente de código em três camadas: AGENTS.md importado pelo CLAUDE.md, regras por caminho, planos, decisões, histórico e pendências em docs/; modelos e T4 em referencia/; este repositório reorganizado |
| 09/12/2026 | `e156bf1` | Temperatura sai do framework (Claude 5.x recusa, Gemini 3.x no padrão 1,0); estabilidade por schema, esforço fixo e cinco passagens; saída codificada para o destino; restrições do Haiku 5.5 e do Sonnet 5.5 em modelos.md; Notion atualizado no mesmo dia |
| 09/12/2026 | (este commit) | Dois modelos de texto (Claude Haiku 5.5 e Gemini 3.5 Flash-Lite): "Escolha de modelo por etapa" reescrita, saem os modelos que não se usam; comparativo de embeddings e rerankers em 3 Investigar; material do Google e da Anthropic na página de Skills como consulta obrigatória (regra 6, prompt de partida, regra de prompts da referência); fine-tuning só no Gemini pela Vertex; modelos.md reescrita; faixa do canvas; Notion no mesmo dia |
| 09/12/2026 | (este commit) | Regra de commits: autor e co-autor no nome do Matheus |
| 09/12/2026 | (framework-plataformas `94b7725`) | Framework de Plataformas e Matriz passam para as três camadas: pendência de 08/12 fechada |
| 09/12/2026 | (este commit) | Organização das instruções e Fontes: o Claude Code lê o `AGENTS.md` direto só sem `CLAUDE.md` e não em todas as sessões; a regra `@AGENTS.md` continua (Notion e regenerar IA no mesmo dia) |
| 09/12/2026 | (este commit) | Link da Matriz de Segurança aponta para o repositório matriz-seguranca, com seções A a T (README, Etapa 0 e Segurança); README com a Matriz na família e revisão de 09/12; Notion no mesmo dia |
| 14/12/2026 | (este commit) | Tiradas as menções ao GPT-5.4 mini e ao GPT-6 Luna: exemplo real da seção Medir (o modelo vira "um modelo de outro provedor, hoje fora do framework") e a lista de modelos que saíram na decisão de 09/12; Notion no mesmo dia |
| 15/12/2026 | (este commit) | Hospitalidade conversacional: piso de toda conversa (dez comportamentos, porta aberta de leve, tratamento padrão), leitura do momento (campo `momento` do extrator, ajuste em código), forma no WhatsApp, gold set elevado, rubrica de 12 critérios com portões G1 a G5 e regras R-F1 a R-F10; abertura sem "como posso ajudar" fixo; passos 0.6 e 0.8; regra 9; skill `hospitalidade-conversacional` no modelo; Notion no mesmo dia |
| 16/12/2026 | (este commit) | Leitura do momento no código de referência: `ExtractionProposal.momento` com evidência literal, conferido em `verify_extraction` (enum fechado; sem evidência, neutro; nunca muda o evento), `ler_momento` soma os sinais em código (caixa alta, repetição; na divergência, irritação) e a orientação ao redator leva `momento` e `ajuste`; cinco testes novos (49) |
| 28/12/2026 | (este commit) | Decisão e plano do gerenciamento da conversa registrados (assuntos, Interpretar em traduzir e ligar, árvore do Investigar, regra de corte, expectativa e catálogo de perguntas, transições com guarda, lacuna de cobertura); nenhum texto do framework mudou ainda |
| 28/12/2026 | (este commit) | Fase 2 do plano de gerenciamento da conversa: núcleo de referência `conversa.py` (contexto com lista fechada, F4 e F4b, ligação código-primeiro, árvore por assunto, expectativa e catálogo de perguntas, guardas G1 a G7, registro e rastro) com 15 casos CONV; 64 testes verdes; módulos antigos intactos até o portão |
| 28/12/2026 | (este commit) | Referência unificada num modelo de estado só: `conversa.py` absorve `contracts.py`, `decision.py` e `turn_control.py` (removidos); `redacao.py` fica com momento e F8; coleta de campos, ação com consequência, limite de esclarecimento e pedido explícito de humano entram no núcleo; suíte de erros portada ao formato novo (tradução e apontamentos); T4 passa a conferir as fronteiras F3, F4, F4b, F5/F9 e F8 pelos nomes novos; 54 testes verdes |
| 28/12/2026 | (este commit) | Fase 3, bloco A (fundação) do gerenciamento da conversa: Fronteiras (F3, F4, F4b nova, F5), Decisão por sinais (faixas nomeadas âncora e marca não conferida; campo da ligação; resposta curta por tipo de pergunta), Máquina de estados (caminho do turno, estado por assunto com guardas, ligação restrita pelo estado, âncoras, pacote do cliente e lacuna de cobertura, casos TUR-001 a TUR-005, métricas), regras 3 e 4 do bloco do AGENTS.md (documento e `referencia/AGENTS.md`), fontes de 28/12; Notion e `docs/FRAMEWORK.md` no mesmo dia |
| 28/12/2026 | (este commit) | Fase 3, bloco B (as seis etapas): Entrada (o turno é um par com expectativa e qualquer autor, Carregar Contexto com agenda e lista fechada, registro do turno com tradução, ligações e agenda antes/depois), Interpretar (traduzir e ligar; contrato em trechos; F3, F4, F4b; seção nova "Ligar — do trecho ao assunto"; responsabilidades e slices), Investigar (seção nova "A árvore por assunto", evidência por ponta, métricas), Resolver (orientação por assunto ativo, anunciar, pergunta do catálogo), Esclarecer (catálogo de perguntas, lacuna de cobertura à parte), Transferir (espera o fim, aceite conferido, agenda no handoff); Notion no mesmo dia |
| 28/12/2026 | (este commit) | Fase 3, bloco C: Etapa 0 (contrato por etapa com traduzir e ligar, passos 0.6 a 0.9, desenho da máquina de estados reescrito como pacote do cliente, guardas, lista fechada, âncoras e catálogo de perguntas, mapa de dados, gate com quatro itens novos), camada de controle (contexto por etapa, estado por assunto e o turno como função, tabela de alertas e agente diário com três alertas novos), evals (taxonomia com SUBJECT_LOST, UNVERIFIED_MOVE, COVERAGE_GAP_MISSED), mapa da arquitetura e perguntas em aberto; Notion no mesmo dia. Fecha o texto normativo da Fase 3 |
| 28/12/2026 | (este commit) | Fase 4 (fechamento) do gerenciamento da conversa: READMEs de bloco (Entrada, Interpretar, Decisão, Investigar, Esclarecer, Saída) no vocabulário novo; quadros do canvas e do fluxo regenerados pelos geradores (post-its e nós com traduzir/ligar, F4b, guardas, pacote do cliente, expectativa); README do repositório fora da seção 3 (fronteiras, estado por assunto, A16, A17, registro do turno, métricas, vocabulário); releitura inteira do `docs/FRAMEWORK.md`: 22 trechos que ainda falavam em posição, tabela de transições, tabela de respostas ou pergunta aberta passam ao modelo novo, e a regra 2 do bloco do AGENTS.md (extrator sem ver o estado) muda no documento e em `referencia/AGENTS.md`; Notion no mesmo dia; 54 testes verdes. Decisão: Langfuse Cloud obrigatório |
| 28/12/2026 | (este commit) | Seção "Implementação do Langfuse" na camada de controle (Langfuse Cloud obrigatório, decisão de 28/12): observabilidade (sessão = conversa, trace = turno, observação por etapa, `agente_id` como tag em todo trace e prefixo de prompt, dataset e evaluator) separada de evaluation (oito scores gravados pelo código com ScoreConfig, prompts por rótulo protegido com reserva, juiz LLM só na redação e em amostra, gold set como dataset e rodadas como experimentos), volume para aprendizado de máquina como alerta por agente, tracing a partir do n8n; self-host sai da tabela de planos como padrão; README e revisão no topo; fontes oficiais do Langfuse consultadas em 28/12; Notion no mesmo dia |

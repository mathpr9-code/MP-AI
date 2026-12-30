# Implementação de referência

Uma implementação pequena, de propósito, em Python, de dez ideias do framework:

- **O gerenciamento da conversa por assuntos** ([`src/mp_agent/conversa.py`](src/mp_agent/conversa.py)): o modelo de estado único da decisão de 28/12/2026, sem modelo. Carregar contexto com a lista fechada de alvos (F3); verificação da tradução (trecho literal, cobertura, F4); ligação com o código primeiro (termo do pacote, opção oferecida, forma conferida, parser) e o modelo só no que sobrou (F4b; marca não conferida nunca fecha, transfere nem executa); a árvore por assunto no Investigar (escopo pelo pacote do cliente, fonte, filtro pelo atributo pedido, coleta de campos com o parser vencendo o modelo, lacuna de cobertura); expectativa gravada antes do envio e catálogo de perguntas que recusa duplo sentido; transições com guarda (G0 a G8: responder, esclarecer, coletar, confirmar ação, executar, fechar, anunciar e transferir só com aceite, limite de esclarecimento, pedido explícito de humano); versão e dono conferidos antes de gravar (F5 e F9); registro do turno só de acréscimo e o rastro para ler. Testado em [`tests/test_conversa.py`](tests/test_conversa.py) (CONV-001 a CONV-012 e TUR-001 a TUR-008).
- **Em volta do redator** ([`src/mp_agent/redacao.py`](src/mp_agent/redacao.py)): leitura do momento somando a leitura do extrator aos sinais em código, e a verificação do texto (F8: fato só da orientação, número só de fato, uma pergunta). Testado em [`tests/test_redacao.py`](tests/test_redacao.py) (TUR-006, SEC-012).
- **A decisão por sinais em três faixas** ([`src/mp_agent/faixas.py`](src/mp_agent/faixas.py)): limiares lidos de [`config/faixas.yaml`](config/faixas.yaml), função pura nota → faixa, caminho seguro na ambígua. Testada em [`tests/test_faixas.py`](tests/test_faixas.py) (TUR-009 e TUR-010).
- **As travas T1 a T4** ([`docs/plano-ativo.json`](docs/plano-ativo.json), [`.claude/settings.json`](.claude/settings.json) e [`.claude/hooks/`](.claude/hooks/), [`scripts/pre-commit`](scripts/pre-commit), [`scripts/conferir_passo.py`](scripts/conferir_passo.py), [`tests/test_arquitetura.py`](tests/test_arquitetura.py)): o agente só edita os arquivos do passo ativo (mais decisões, histórico, pendências e handoff, sempre editáveis), e só depois do `autorizo` do Matheus no passo; AGENTS.md, CLAUDE.md, plano ativo, plano aprovado, `.claude/`, `.git/hooks`, `scripts/pre-commit`, `.env.keys`, `--no-verify`, `-n`, `core.hooksPath` e `push --force` são bloqueados com código 2, e um comando de Bash ou PowerShell que escreve passa pela mesma trava que a edição: [`trava.py`](.claude/hooks/trava.py) lê o comando como o shell lê e, na dúvida ou com defeito, bloqueia; no início da sessão, o hook mostra o passo ativo; commit só com pytest, bandit, ruff, a conferência das instruções, a conferência do passo e a prova de bloqueio verdes. A conferência do passo é a regra 18 em código: passo sem `proposta` (o quê, por quê, verificado, testado, impacto), arquivo fora do passo, correção sem `causa` (etapa, fronteira, rastro) ou sem caso novo na suíte, e código com marcador de remendo ou erro engolido recusam o commit. `bash .claude/hooks/prova.sh` demonstra cada bloqueio dos hooks; `tests/test_arquitetura.py` prova os do commit.
- **As instruções do agente de código em três camadas** ([`AGENTS.md`](AGENTS.md), [`CLAUDE.md`](CLAUDE.md), [`.claude/rules/`](.claude/rules/), [`docs/`](docs/)): o modelo que todo projeto copia no passo 0.5. O `AGENTS.md` é a fonte única das regras de toda sessão (o bloco "Regras do framework — uma por etapa" e o mapa), importado pelo `CLAUDE.md` com `@AGENTS.md`; as regras de prompts, máquina e testes carregam só quando o agente mexe nesses arquivos; plano, decisões, histórico e pendências moram em `docs/`. [`scripts/conferir_instrucoes.py`](scripts/conferir_instrucoes.py) é a T4 das instruções: confere o import, as 200 linhas do que carrega sempre, o `paths:` de cada regra, o mapa e o plano citado.
- **As regras de canal** ([`src/mp_agent/channel.py`](src/mp_agent/channel.py)): janela de 24 horas na transferência, próximo atendimento humano pelo calendário e expiração do estado. Testadas em [`tests/test_channel.py`](tests/test_channel.py) (SEC-019 e SEC-020).
- **A suíte de erros como dado** ([`tests/error_suite/`](tests/error_suite/)): cada caso é um arquivo YAML; um único executor roda todos.
- **Medição e replay, só a estrutura** ([`src/mp_agent/medicao.py`](src/mp_agent/medicao.py), [`scripts/medir_traducao.py`](scripts/medir_traducao.py), [`scripts/replay.py`](scripts/replay.py), [`docs/evals/gold/FORMATO.md`](docs/evals/gold/FORMATO.md)): a tradução de um extrator comparada ao gold set em N passagens (acerto exato, acerto por trecho, estabilidade), e conversas registradas passando de novo pelo núcleo, fora do ar, com a lista de divergências. Quem chama o modelo é uma função que cada agente fornece; cada agente tem o seu gold set, o seu tamanho e os seus campos (decisão de 28/12/2026). Testado em [`tests/test_medicao.py`](tests/test_medicao.py).
- **O modelo de dados e a leitura da IA** ([`db/migrations/`](db/migrations/), [`docs/data/modelo.md`](docs/data/modelo.md), [`src/mp_agent/dados.py`](src/mp_agent/dados.py)): cada fato em um lugar só, com dono e responsável; a IA lê uma visão com uma linha por fato, com origem e validade, nunca as tabelas. O teste de alcance confere que todo assunto da IA chega a dado em dia e que todo dado tem caminho; o de restrições, que a validade está no próprio banco. O exemplo é uma clínica fictícia ([`src/mp_agent/exemplo.py`](src/mp_agent/exemplo.py)).
- **Auditoria, árvore e plano que muda** ([`scripts/auditar.py`](scripts/auditar.py), [`docs/auditorias/CRITERIOS.md`](docs/auditorias/CRITERIOS.md), [`scripts/conferir_arvore.py`](scripts/conferir_arvore.py), [`scripts/trazer_framework.py`](scripts/trazer_framework.py)): um comando só antes do deploy, que grava o registro quando tudo está verde; a árvore do projeto conferida por teste; plano substituído recusado como plano que vale; o framework dentro do projeto, em partes e com versão. Toda rodada de teste grava o seu registro em `docs/evals/rodadas/`.

O extrator em si (a chamada ao LLM) fica fora daqui de propósito: os casos fornecem a saída dele em `traducao` (e, quando o código não ligou um trecho, os `apontamentos` do modelo), que é exatamente como os casos rodam no framework, sem modelo.

Os nomes dos movimentos ficam em inglês (`answer`, `clarify`, `collect`, `confirm`, `execute`, `check`, `announce_transfer`, `transfer`, `close`, `none`…) porque são o contrato com o redator; o restante está em português.

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt && pip install -e .
pytest -v
bash .claude/hooks/prova.sh                      # prova de bloqueio das travas
python scripts/conferir_instrucoes.py            # instruções em três camadas, plano que vale e framework no projeto
python scripts/conferir_arvore.py                # a árvore do projeto
python scripts/auditar.py                        # auditoria antes do deploy (árvore de trabalho limpa)
cp scripts/pre-commit .git/hooks/pre-commit      # T3 (na raiz do clone, ajuste o caminho)
```

Saída esperada: 118 testes passando, a prova de bloqueio com todas as travas bloqueando e a auditoria aprovada. As versões são as do `requirements.txt`: com outras, a auditoria reprova. Depuração: `.vscode/launch.json` (debugpy) roda a máquina e o pytest.

## Guardas de `decidir()`

A ordem importa: a primeira guarda que casa decide.

| Guarda | Regra | Caso |
| --- | --- | --- |
| G6 | Transferência só com aceite registrado na expectativa de transferência | CONV-007, SEC-002 |
| G6b | Pedido explícito de humano, com termo do pacote, transfere | ERR-0044 |
| G8 | Atingido o limite de esclarecimentos, para de perguntar e transfere | ERR-0045 |
| corte | Marca não conferida só diz o que entendeu; nunca fecha, transfere nem executa | CONV-009, SEC-001 |
| G4 | Campo obrigatório vazio: uma pergunta por vez, pelo próximo campo | ERR-0046, ERR-0042 |
| G4c | Ação com consequência exige confirmação explícita; recusa pergunta o que mudar | SEC-011, ERR-0043 |
| G1 | Ponta com fato filtrado e ainda não dito: responde só isso. Pedido sem atributo sai com os itens em destaque do modelo de dados, sem pergunta de opções; o resto sai quando perguntado | CONV-001, CONV-002, CONV-004, CONV-005, ERR-0048 |
| G1b | Pergunta repetida: o fato sai de novo, marcado para nova explicação, sem lacuna; na terceira vez o assunto vai para a equipe | ERR-0049, ERR-0050 |
| G2 | A base tem mais de uma resposta e o cliente não disse o que as distingue, seja o contexto (adulto ou infantil), seja o dono do fato (a unidade, o profissional): pergunta de escolha com as opções da base, uma por vez. Opção literal, numerada, ordinal ou termo do pacote é âncora; o que já foi dito responde direto | ERR-0052 a ERR-0055, DADO-010 a DADO-014, TUR-002b |
| G3 | Assunto sem pontas abertas: check de fechamento; pergunta no mesmo turno vence o fecho | CONV-003 |
| G5 | Nenhum assunto da IA aberto e há assunto para a equipe: anuncia e espera o aceite | CONV-007, CONV-008 |
| G5b | Falta o atributo pedido: junto com o anúncio, diz o que a base tem do assunto e nomeia o que falta | ERR-0047, ERR-0051 |
| G0 | Cortesia sem pergunta aberta: gravada, sem efeito | SEC-003 |
| G7 | Nada aberto, nada para a equipe: encerra | CONV-006 |

## Adicionar um caso

Copie qualquer arquivo de `tests/error_suite/cases/`, descreva a menor conversa que reproduz o bug e a conduta esperada, e rode `pytest`. O caso novo precisa falhar antes da correção e passar depois, com todos os outros continuando verdes.

# Implementação de referência

Uma implementação pequena, de propósito, em Python, de oito ideias do framework:

- **O gerenciamento da conversa por assuntos** ([`src/mp_agent/conversa.py`](src/mp_agent/conversa.py)): núcleo da decisão de 28/12/2026, sem modelo. Carregar contexto com a lista fechada de alvos; verificação da tradução (trecho literal, cobertura, F4); ligação com o código primeiro e o modelo só no que sobrou (F4b, marca não conferida); a árvore por assunto no Investigar (escopo pelo pacote do cliente, fonte, filtro pelo atributo pedido, lacuna de cobertura); expectativa gravada antes do envio e catálogo de perguntas; transições com guarda (G1 a G7); registro do turno só de acréscimo e o rastro para ler. Testado em [`tests/test_conversa.py`](tests/test_conversa.py) (CONV-001 a CONV-012). Enquanto o Matheus não aprova o comportamento (portão da Fase 2 do plano), os módulos antigos abaixo continuam como estão; a unificação vem depois.
- **A camada de decisão como função pura** ([`src/mp_agent/decision.py`](src/mp_agent/decision.py)): recebe a interpretação do extrator, o estado e a conversa, e devolve uma conduta. Sem LLM, sem I/O, testável por completo.
- **A máquina de estados da conversa** ([`src/mp_agent/turn_control.py`](src/mp_agent/turn_control.py)): tabela de transições (evento fora dela é recusado), caminho determinístico para sim/não e opções numeradas, tabela de respostas por intenção com não sei, orientação ao redator (`Guidance`: conteúdo, não frase), fronteiras F3 e F4 (`verify_envelope`, `verify_extraction`: o que entra e o que sai do extrator, contra mensagem, catálogo e posição), verificador de fatos e checagem de turno obsoleto antes de enviar. Testado em [`tests/test_turn_control.py`](tests/test_turn_control.py) (TUR-001 a TUR-008).
- **A decisão por sinais em três faixas** ([`src/mp_agent/faixas.py`](src/mp_agent/faixas.py)): limiares lidos de [`config/faixas.yaml`](config/faixas.yaml), função pura nota → faixa, caminho seguro na ambígua. Testada em [`tests/test_faixas.py`](tests/test_faixas.py) (TUR-009 e TUR-010).
- **As travas T1 a T4** ([`docs/plano-ativo.json`](docs/plano-ativo.json), [`.claude/settings.json`](.claude/settings.json) e [`.claude/hooks/`](.claude/hooks/), [`scripts/pre-commit`](scripts/pre-commit), [`tests/test_arquitetura.py`](tests/test_arquitetura.py)): o agente só edita os arquivos do passo ativo (mais decisões, histórico, pendências e handoff, sempre editáveis); AGENTS.md, CLAUDE.md, plano ativo, plano aprovado, `.claude/`, `.env.keys`, `--no-verify` e `push --force` são bloqueados com código 2; no início da sessão, o hook mostra o passo ativo; commit só com pytest, bandit, a conferência das instruções e a prova de bloqueio verdes. `bash .claude/hooks/prova.sh` demonstra cada bloqueio.
- **As instruções do agente de código em três camadas** ([`AGENTS.md`](AGENTS.md), [`CLAUDE.md`](CLAUDE.md), [`.claude/rules/`](.claude/rules/), [`docs/`](docs/)): o modelo que todo projeto copia no passo 0.5. O `AGENTS.md` é a fonte única das regras de toda sessão (o bloco "Regras do framework — uma por etapa" e o mapa), importado pelo `CLAUDE.md` com `@AGENTS.md`; as regras de prompts, máquina e testes carregam só quando o agente mexe nesses arquivos; plano, decisões, histórico e pendências moram em `docs/`. [`scripts/conferir_instrucoes.py`](scripts/conferir_instrucoes.py) é a T4 das instruções: confere o import, as 200 linhas do que carrega sempre, o `paths:` de cada regra, o mapa e o plano citado.
- **As regras de canal** ([`src/mp_agent/channel.py`](src/mp_agent/channel.py)): janela de 24 horas na transferência, próximo atendimento humano pelo calendário e expiração do estado. Testadas em [`tests/test_channel.py`](tests/test_channel.py) (SEC-019 e SEC-020).
- **A suíte de erros como dado** ([`tests/error_suite/`](tests/error_suite/)): cada caso é um arquivo YAML; um único executor roda todos.

O extrator em si (a chamada ao LLM) fica fora daqui de propósito: os casos fornecem a saída dele em `interpretation`, que é exatamente como os casos de decisão rodam no framework, sem modelo.

Os nomes de campos e condutas no código ficam em inglês (`answer`, `clarify`, `transfer`…) porque são o contrato entre as etapas; o restante está em português.

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt && pip install -e .
pytest -v
bash .claude/hooks/prova.sh                      # prova de bloqueio das travas
python scripts/conferir_instrucoes.py            # instruções em três camadas
cp scripts/pre-commit .git/hooks/pre-commit      # T3 (na raiz do clone, ajuste o caminho)
```

Saída esperada: 64 testes passando e a prova de bloqueio com todas as travas bloqueando. Depuração: `.vscode/launch.json` (debugpy) roda a máquina e o pytest.

## Regras implementadas em `decide()`

A ordem importa: a primeira regra que casa decide.

| Ordem | Regra | Caso |
| --- | --- | --- |
| 1 | Toda citação precisa existir literalmente no turno citado | ERR-0041 |
| 2 | Atingido o limite de esclarecimento, para de perguntar e transfere | ERR-0045 |
| 3 | Pedido explícito e citado por um humano é transferido | ERR-0044 |
| 4 | A resposta é resolvida contra a pergunta aberta que ela responde (o turno é um par) | SEC-001, SEC-002, ERR-0043 |
| 5 | Resposta curta sem pergunta aberta não dispara nada | SEC-003 |
| 6 | Ação com consequência é confirmada antes de chamar a ferramenta | SEC-011 |
| 7 | Fatos entram no estado como eventos; campo faltando gera uma pergunta | ERR-0042, ERR-0046 |

## Adicionar um caso

Copie qualquer arquivo de `tests/error_suite/cases/`, descreva a menor conversa que reproduz o bug e a conduta esperada, e rode `pytest`. O caso novo precisa falhar antes da correção e passar depois, com todos os outros continuando verdes.

# AGENTS.md — <nome do projeto>

Regras deste repositório para qualquer agente de código (Claude Code, Codex, Cursor e outros). Leia este arquivo
inteiro antes de qualquer passo. Ele é curto de propósito: junto com o CLAUDE.md, até 200 linhas. O detalhe fica nos
arquivos do mapa, no fim, que você abre quando o assunto aparece.

Agente conversacional do cliente <cliente>, feito com o Framework de Arquitetura Conversacional (`docs/FRAMEWORK.md`).

## Como trabalhar

- Fale sempre em português com o Matheus.
- O plano em execução é `docs/plano-ativo.json`. Execute só o passo ativo, nos arquivos que ele permite. Fora disso a
  trava bloqueia: não tente contornar; explique na conversa o que precisa e por quê.
- Este arquivo, o CLAUDE.md, `.claude/`, o plano aprovado e o plano ativo só o Matheus muda. Tudo que não está escrito
  no passo ativo (recomendação, refatoração, dependência, arquivo novo, mudança de abordagem, passo ou plano novo) é
  proposta com contexto, no campo `proposta` do passo e na conversa: o quê, por quê, o que verificou, o que testou, o
  que muda. O sim é a palavra **autorizo**, escrita pelo Matheus no campo `autorizacao` do passo; sem ela a trava
  bloqueia toda edição e todo comando que escreve, inclusive no terminal (regra 18).
- Ferramenta que age fora do repositório (MCP que muda, banco, n8n, envio por HTTP) só se estiver em
  `ferramentas_permitidas` do passo. Bloqueou por engano: mostre o comando e pare; o caso entra na prova da trava.
- Toda decisão do Matheus ou do cliente é registrada em `docs/decisoes/` antes de qualquer execução que dependa dela;
  escolha de peça com medição vira ADR em `docs/architecture/decisions/`. Decisão nunca entra aqui nem no CLAUDE.md.
- Antes de perguntar, consulte `docs/decisoes/` e o plano: o que já foi decidido não se pergunta de novo.
- Terminou o passo: mostre a evidência pedida e pare. Quem muda o estado (implementado → validado → autorizado) é o
  Matheus. Testes verdes não autorizam publicar.
- Decisões, histórico, pendências e handoff você registra sem pedir passo novo, mas só com o `autorizo` no passo ativo;
  sem ele, nada é editado, nem os registros. Ao fim da sessão: `docs/plans/handoff.md`, `docs/historico.md` e
  `docs/pendencias.md` atualizados.

## Regras do framework — uma por etapa

0. Etapa 0 antes de código: nenhum prompt, fluxo ou módulo começa antes do gate
   (`docs/plans/gate-0.md` assinado). Toda mudança termina com a releitura de
   `docs/FRAMEWORK.md` inteiro; o que ficou incoerente é corrigido no mesmo commit.
1. Entrada só pelo Fluxo padrão: mídia, buffer, trava e Carregar Contexto antes de
   qualquer modelo. Toda mensagem tem resposta (`docs/blocks/entrada.md`).
2. O extrator só traduz língua para código: não julga, não decide, não planeja. Sem ver
   o estado, devolve trechos literais da mensagem atual com ato e menções; nenhum campo de
   assunto, posição, resposta ou transferência; ligar é do código (`docs/architecture/extrator.md`).
3. O estado é do código, por assunto: situação, pontas e expectativa só mudam por efeito
   de ligação conferida ou por guarda satisfeita; marca não conferida nunca fecha,
   transfere nem executa (`docs/architecture/dados-estados.md`).
4. Escopo, atributos e fontes vêm do pacote do cliente, por tipo de assunto; sem linha ou
   sem dado, lacuna de cobertura: alerta e equipe (`docs/conversation/respostas.yaml`).
   O Investigar cruza o que a base tem do assunto com o pedido: sem atributo, os itens em
   destaque; faltando o atributo, diz o que tem e transfere; resposta que muda com o
   contexto ou com o dono do fato, pergunta com as opções da base; nada é dito fora da base
   (`docs/data/modelo.md`).
5. O redator recebe orientação, nunca frase: aconteceu, precisa, opções, resposta
   base; os exemplos do prompt ensinam o caminho, não a frase. Verificador em código
   antes de enviar (`prompts/redator.md`, `docs/blocks/resolver.md`).
6. Medir antes de escolher: nenhuma peça com modelo (modelo, prompt, embedding,
   reranker) entra sem rodada registrada em `docs/evals/rodadas/` e ADR. Critério
   escrito antes; `rodar_casos.py` para conversa, `medir_rag.py` para busca. Modelos
   de texto: Claude Haiku 5.5 e Gemini 3.5 Flash-Lite; antes de prompt, chamada ou
   parâmetro, consultar o material do modelo na página de Skills do Notion.
7. Gold set: desenvolvimento, regressão e holdout separados por conversa; o que foi
   exemplo de prompt não mede; juiz LLM só calibrado contra rótulo humano
   (`docs/evals/gold/`).
8. Todo erro vira caso em `tests/error_suite/` antes da correção; nada é publicado
   com a suíte vermelha.
9. Core e persona separados: regra no core, voz em `persona.yaml` e `voz.yaml`. Toda fala
   segue o piso de hospitalidade e a leitura do momento (skill `hospitalidade-conversacional`).
10. Canal: janela de 24 h, horário humano, expiração e retomada vêm de
    `docs/conversation/canal.yaml`; o código calcula, o modelo recebe o fato.
11. Segredos: dotenvx com chaves no cofre; nunca ler `.env.keys` nem imprimir segredo.
12. Commits: autor e co-autor (Co-Authored-By) Matheus Pereira Ribeiro; nenhum outro
    nome e sem link de sessão; mensagem em português dizendo o que e por quê.
13. Toda saída de modelo é verificada em código na fronteira antes de seguir (F1 a F10 em
    "Fronteiras de verificação"): o que entra no extrator, o que sai dele (mensagem, catálogo,
    posição), o que chega à máquina, o que o Investigar devolve e o que o redator escreve.
    Modelo verificando modelo é medida em amostra, nunca portão. Toda fronteira tem caso
    na suíte de erros.
14. Decisão por sinais: campo que muda o caminho do atendimento decide por sinal
    independente do extrator, em três faixas calibradas em `config/faixas.yaml`; na
    ambígua, o caminho seguro. Mesma leitura e mesmos sinais, mesma decisão. Falha no
    extrator é hipótese de arquitetura antes de ser de prompt.
15. Travas: trabalhar só no passo ativo de `docs/plano-ativo.json`; hooks em
    `.claude/settings.json` bloqueiam o resto; commit só com pytest, bandit e ruff verdes;
    go-live só no estado `autorizado` e com a auditoria do commit aprovada
    (`python scripts/auditar.py`).
16. Stack Python: `requirements.txt` fixo e sempre instalado, `pytest`, `bandit`, `ruff`,
    `pip-audit`, `debugpy`; antes de fixar versão, conferir se é a mais recente. Linux; no
    Windows, WSL. Pastas só as da árvore do projeto (`scripts/conferir_arvore.py`).
17. Instruções em três camadas: este arquivo (regras de toda sessão e o mapa), importado
    pelo CLAUDE.md, até 200 linhas somando o que carrega sempre; regra de uma parte do
    código em `.claude/rules/` com `paths:`; plano, decisão, histórico e pendências em
    `docs/`. A T4 confere (`scripts/conferir_instrucoes.py`). Plano que muda é substituído
    em arquivo novo, nunca editado; o framework fica em `docs/framework/`, para consulta.
18. Perguntar com contexto, corrigir na causa, sem remendo: nada fora do passo ativo sem
    proposta (o quê, por quê, verificado, testado, impacto) e sem o `autorizo` do Matheus
    no passo; comando no terminal passa pela mesma trava que a edição; toda correção
    segue o rastro do turno (registro e trace no Langfuse) até a etapa onde o erro nasceu,
    o caso é escrito nela, a correção é feita nela e a suíte inteira roda depois; nenhum
    `if` para um caso, `except` que engole erro, valor fixo para passar teste ou ajuste de
    prompt para tapar erro de código. A T3 confere (`scripts/conferir_passo.py`, `ruff`).
19. Comando que mexe no que é do Matheus (instalar o que é protegido, enviar ao GitHub,
    deploy, banco, n8n, segredos) o agente não roda por conta própria: entrega o comando
    pronto, diz onde rodar (terminal do WSL, ou Git Bash quando for o caso) e o que deve
    aparecer; o Matheus roda e devolve a saída. Testes, conferências e auditoria, o agente
    roda. A T2 barra o protegido, o banco, o n8n e as chaves; a T5, o deploy.

O como de cada regra, para a parte do código em que ela vale, está em `.claude/rules/`.

## Stack e comandos

```
python -m pip install -r requirements.txt          # dependências, versões fixas (==)
python -m pytest -q                                # verificação (precisa estar verde)
python -m bandit -q -lll -r src                    # segurança do código
python -m ruff check src tests scripts             # código limpo (regra 18)
python scripts/conferir_instrucoes.py              # três camadas, mapa e plano
python scripts/conferir_passo.py                   # proposta, causa e remendo (regra 18)
bash .claude/hooks/prova.sh                        # prova de bloqueio das travas
cp scripts/pre-commit .git/hooks/pre-commit        # uma vez por clone, o Matheus: trava do commit
```

Dependência nova entra no `requirements.txt` no mesmo commit em que entra no código.

## Commits — regra obrigatória

Todo commit deste repositório sai com a identidade do Matheus:
- autor e committer: Matheus Pereira Ribeiro <247633548+mathpr9-code@users.noreply.github.com>
- antes do primeiro commit da sessão, conferir com git config user.name e git config user.email;
  se estiver diferente, configurar no repositório com git config user.name e git config user.email
- co-autoria também no nome do Matheus: a mensagem termina com a linha
  Co-Authored-By: Matheus Pereira Ribeiro <247633548+mathpr9-code@users.noreply.github.com>;
  nenhum outro nome, nenhuma linha de co-autoria do agente, sem link de sessão e sem
  assinatura de ferramenta, na mensagem de commit e na descrição de PR;
- mensagem de commit em português, dizendo o que mudou e por quê.

## Segredos — regra obrigatória

Este projeto usa .env cifrado com dotenvx. As chaves privadas ficam no Bitwarden Secrets Manager (projeto: <nome-do-projeto>, id: <id-do-projeto>). O id não é segredo.

O agente:
- pode ler e versionar o .env e o .env.production cifrados (valores "encrypted:");
- nunca abre, lê, imprime, copia ou resume .env.keys, nem qualquer arquivo com chave privada, token ou senha;
- nunca roda comandos que exibem segredos: dotenvx decrypt, dotenvx get, bws secret get, bws secret list, printenv, env, Get-ChildItem Env:, echo de variáveis de ambiente;
- nunca roda bws run nem npm run dev:seguro; quem roda a aplicação com segredos é Matheus, no terminal dele;
- quando precisar de uma variável secreta nova, informa o nome e pede para Matheus rodar: npx dotenvx set NOME_DA_VARIAVEL
- se encontrar um segredo em texto (código, log, documento, commit), para, avisa Matheus e não repete o valor.

## Onde está cada coisa (abra quando o assunto aparecer)

| Assunto | Arquivo |
|---|---|
| Passo ativo, arquivos permitidos, critério, estado, proposta, autorizo, causa e plano citado | `docs/plano-ativo.json` |
| Texto inteiro de cada plano aprovado; gate e handoff | `docs/plans/` |
| Decisões do Matheus e do cliente, uma por arquivo, com data e motivo | `docs/decisoes/` |
| Passos concluídos, com data e prova (commit, teste) | `docs/historico.md` |
| O que está em aberto, com responsável | `docs/pendencias.md` |
| Regras que valem só para uma parte do código | `.claude/rules/` |
| As travas e o que cada uma bloqueia | `.claude/hooks/` |
| Limiares das três faixas por campo | `config/faixas.yaml` |
| Suíte de erros, um caso por arquivo | `tests/error_suite/` |
| Como os dados do cliente ficam guardados e por onde a IA lê | `docs/data/modelo.md`, `db/migrations/` |
| Auditoria antes do deploy: critérios e registros | `docs/auditorias/CRITERIOS.md`, `scripts/auditar.py` |
| A árvore do projeto e o que ela recusa | `scripts/conferir_arvore.py` |
| Cache de resposta: a chave, o que não entra e os casos | `src/mp_agent/cache.py`, `tests/test_cache.py` |
| O framework, em partes, para consulta (fica em docs/framework/) | `scripts/trazer_framework.py` |
| Gold set, rodadas de medição e registro de replay | `docs/evals/gold/FORMATO.md`, `docs/evals/rodadas/` |

# Regra 18: perguntar com contexto, corrigir na causa, sem remendo — e tudo isso como trava

**Data:** 28/12/2026
**Quem decidiu:** Matheus

## Decisão

Entra no bloco "Regras do framework — uma por etapa" a regra 18, e ela vira trava, não lembrete:

1. **Perguntar com contexto.** Tudo que o agente de código for fazer fora do que está escrito no passo ativo
   (recomendação, refatoração, dependência, arquivo novo, mudança de abordagem, passo ou plano novo) é proposta antes
   de ser ação, com o contexto inteiro: o que pretende fazer, por que esse caminho e não outro, o que já verificou e
   testou, o que muda no projeto. Só executa com o sim. Objetividade não substitui contexto: sem o porquê, a
   recomendação fica confusa e a decisão sai errada. O campo `proposta` do passo (`o_que`, `por_que`, `verificado`,
   `testado`, `impacto`) registra isso no plano, não só no chat.
2. **Corrigir na causa, nunca o sintoma.** Toda correção começa pelo rastro do turno (registro do turno e trace no
   Langfuse) até a etapa onde o erro nasceu; um erro do redator costuma nascer no Carregar Contexto. O caso da suíte é
   escrito nessa etapa, a correção é feita nela e a suíte inteira roda depois. Passo `correcao` leva `causa` (etapa,
   fronteira, rastro) e exige caso novo ou alterado em `tests/error_suite/cases/`.
3. **Código limpo, sem remendo.** Nenhum `if` para um caso, nenhum `except` que engole erro, nenhum valor fixo para
   passar teste, nenhum ajuste de prompt para tapar erro de código. O `ruff` (regras fixadas no `pyproject.toml`) e o
   teste de remendo (`TODO`, `FIXME`, `HACK`, `XXX`, `workaround`, `gambiarra`, `except ...: pass` em `src/`) pegam o
   que a máquina consegue pegar; o resto é revisão do Matheus, que a proposta torna visível.

Como trava: `scripts/conferir_passo.py` roda no T3 (pre-commit) e recusa o commit nos três casos; os casos de
bloqueio têm prova em `tests/test_arquitetura.py`. Vale para o framework de IA, para o Framework Chatbot e para todo
projeto que copia `referencia/`.

4. **O sim é a palavra `autorizo`, escrita pelo Matheus, e o terminal não é furo** (complemento de 28/12, 18h20).
   A trava só libera o passo ativo quando o campo `autorizacao.texto` do passo é `autorizo`; "ok" no chat não
   libera nada, e o agente não preenche esse campo porque o plano é protegido. Comando no terminal (`Bash`) passa
   pela mesma trava que a edição: escrita em arquivo protegido ou fora do passo (redirecionamento, `sed -i`, `tee`,
   `cp`, `mv`, `rm`, `touch`, interpretador inline, heredoc) é bloqueada; `git commit -n`, `--no-verify`,
   `core.hooksPath`, `push --force` e `.env.keys` são recusados em qualquer forma; `.git/hooks` e
   `scripts/pre-commit` entram nos protegidos.

5. **Os registros também dependem do `autorizo`** (complemento de 28/12, 18h30). Decisões, histórico, pendências e
   handoff continuam fora da lista de arquivos do passo (o agente registra sem pedir passo novo), mas não fora da
   permissão: sem o `autorizo` no passo ativo, nem os registros passam. Tudo depende da permissão do Matheus.

6. **A trava lê o comando, não procura texto** (correção de 28/12, 18h35, com o `autorizo` do Matheus). A versão do
   item 4 procurava `>` em qualquer lugar do comando e lia o fim do e-mail na linha `Co-Authored-By` como
   redirecionamento: barrava o commit que a regra 12 exige, e também `2>&1`. Deixava passar arquivo sem extensão,
   `git checkout` de arquivo e PowerShell, e liberava tudo quando o hook falhava (conteúdo grande, pasta corrente
   diferente da raiz, máquina sem `python3`). O que muda: leitor de comandos único (`trava.py`); PowerShell, Monitor,
   MCP, banco e envio por HTTP na trava, com `ferramentas_permitidas` no passo; protegido só em comando de leitura
   conhecido; hook com defeito bloqueia; a T3 recusa no commit todo arquivo fora do passo e lê JS/TS;
   `comandos_proibidos` e `protegidos_do_projeto` no plano, para o projeto barrar uma trava antiga; a proposta
   aparece inteira no início da sessão, porque o `autorizo` libera o passo todo.
   Limite aceito: o hook não vê o que um programa grava por dentro; a rede é a T3, e a chave fica fora da pasta.

## Por quê

A trava existe para o modelo fazer o que foi planejado, não o que ele quer. O que estava só em texto ("proponha e
espere a aprovação", "corrigido na causa") não segura: o agente recomenda e já faz, trata o sintoma onde o erro
apareceu, e o projeto acumula remendo até precisar ser regenerado. Com a regra em código, a permissão fica registrada,
a causa fica mapeada e o remendo é recusado antes do commit.

## Fontes

Hooks do Claude Code (código de saída 2 bloqueia), já citados na seção "Travas — passo 0.5b" do `docs/FRAMEWORK.md`.
- Consultadas em 28/12/2026: [hooks](https://code.claude.com/docs/en/hooks) (só o código 2 bloqueia, `onFailure`, pasta corrente, nomes de MCP), [ferramentas](https://code.claude.com/docs/en/tools-reference) (PowerShell e Monitor) e [permissões](https://code.claude.com/docs/en/permissions) (a regra que nega `Read` vale para Grep e Glob, em melhor esforço).

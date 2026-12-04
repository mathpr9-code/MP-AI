# CLAUDE.md — MP-AI

Regras para qualquer agente de código que trabalhe neste repositório.

## Commits — regra obrigatória

Todo commit deste repositório sai com a identidade do Matheus:
- autor e committer: Matheus Pereira Ribeiro <247633548+mathpr9-code@users.noreply.github.com>
- antes do primeiro commit da sessão, conferir com git config user.name e git config user.email;
  se estiver diferente, configurar no repositório com git config user.name e git config user.email
- sem linha de co-autoria (Co-Authored-By), sem link de sessão e sem assinatura de
  ferramenta na mensagem de commit nem na descrição de PR; o único nome no commit é o do autor;
- mensagem de commit em português, dizendo o que mudou e por quê.

## Regras do framework — uma por etapa

Este repositório é o framework, não um agente; o bloco abaixo é o modelo que todo projeto de agente copia para o seu `CLAUDE.md` (Etapa 0, passo 0.5) e que vale aqui onde houver o arquivo (referência, quadros, documento).

0. Etapa 0 antes de código: nenhum prompt, fluxo ou módulo começa antes do gate
   (`docs/plans/gate-0.md` assinado). Toda mudança termina com a releitura de
   `docs/FRAMEWORK.md` inteiro; o que ficou incoerente é corrigido no mesmo commit.
1. Entrada só pelo Fluxo padrão: mídia, buffer, trava e Carregar Contexto antes de
   qualquer modelo. Toda mensagem tem resposta (`docs/blocks/entrada.md`).
2. O extrator só traduz língua para código: não julga, não decide, não planeja. Schema
   da posição atual, uma tarefa por chamada, evidência literal da mensagem atual, nenhum
   campo de posição, resposta ou transferência (`docs/architecture/extrator.md`).
3. A posição é do código: só muda por evento aceito na tabela de transições; evento
   fora dela é recusado (`docs/architecture/dados-estados.md`).
4. A resposta vem da tabela por intenção; sem entrada, não sei e transferência
   (`docs/conversation/respostas.yaml`).
5. O redator recebe orientação, nunca frase: aconteceu, precisa, opções, resposta
   base; os exemplos do prompt ensinam o caminho, não a frase. Verificador em código
   antes de enviar (`prompts/redator.md`, `docs/blocks/resolver.md`).
6. Medir antes de escolher: nenhuma peça com modelo (modelo, prompt, embedding,
   reranker) entra sem rodada registrada em `docs/evals/rodadas/` e ADR. Critério
   escrito antes; `rodar_casos.py` para conversa, `medir_rag.py` para busca.
7. Gold set: desenvolvimento, regressão e holdout separados por conversa; o que foi
   exemplo de prompt não mede; juiz LLM só calibrado contra rótulo humano
   (`docs/quality/gold/`).
8. Todo erro vira caso em `tests/error_suite/` antes da correção; nada é publicado
   com a suíte vermelha.
9. Core e persona separados: regra no core, voz em `persona.yaml` e `voz.yaml`.
10. Canal: janela de 24 h, horário humano, expiração e retomada vêm de
    `docs/conversation/canal.yaml`; o código calcula, o modelo recebe o fato.
11. Segredos: dotenvx com chaves no cofre; nunca ler `.env.keys` nem imprimir segredo.
12. Commits: autor Matheus Pereira Ribeiro; sem co-autoria (Co-Authored-By) e sem link de
    sessão; mensagem em português dizendo o que e por quê.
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
    `.claude/settings.json` bloqueiam o resto; commit só com pytest e bandit verdes;
    go-live só no estado `autorizado`. Este arquivo tem até 200 linhas; histórico em
    `docs/historico.md`.
16. Stack Python: `requirements.txt` fixo, `pytest`, `bandit`, `debugpy`.

## Como editar o framework

- Toda mudança termina com a releitura do `docs/FRAMEWORK.md` inteiro (regra 7 de "Como usar este documento"): contagens, nomes, quadros, fluxo, contratos, casos SEC e TUR, READMEs de bloco e este README. O que ficou incoerente é corrigido no mesmo commit.

- A fonte de verdade é a página do Notion, exportada para `docs/FRAMEWORK.md`. Depois de exportar, rodar `python scripts/dividir_framework.py`; não editar `docs/partes/` à mão.
- Os quadros são gerados por `scripts/diagramas/` (`canvas_agente.py`, `fluxo_agente.py`); diagrama é sempre `.excalidraw.json`, PNG só como prévia.
- Antes de publicar mudança em `referencia/`, rodar `pytest` dentro de `referencia/`.

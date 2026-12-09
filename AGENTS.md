# AGENTS.md — MP-AI (Framework de Arquitetura Conversacional)

Regras deste repositório para qualquer agente de código (Claude Code, Codex, Cursor e outros). Leia este arquivo
inteiro antes de qualquer passo. Ele é curto de propósito: junto com o CLAUDE.md, até 200 linhas. O detalhe fica nos
arquivos do mapa, no fim, que você abre quando o assunto aparece.

Este repositório é o framework, não um agente. O que todo projeto de agente copia (AGENTS.md, CLAUDE.md, `.claude/`,
plano ativo, planos, decisões, histórico, pendências e a T4 das instruções) está como modelo em `referencia/`.

## Como o framework é construído

- A fonte de verdade é a página do Notion, exportada para `docs/FRAMEWORK.md`. Mudança feita aqui é feita também no
  Notion, no mesmo dia, e vice-versa.
- Depois de exportar, rodar `python scripts/dividir_framework.py`; não editar `docs/partes/` à mão.
- Os quadros são gerados por `scripts/diagramas/` (`canvas_agente.py`, `fluxo_agente.py`); diagrama é sempre
  `.excalidraw.json`, PNG só como prévia.
- Antes de publicar mudança em `referencia/`, rodar `pytest` dentro de `referencia/`.

## Como trabalhar

- Fale sempre em português com o Matheus.
- Toda mudança termina com a releitura do `docs/FRAMEWORK.md` inteiro (regra 7 de "Como usar este documento"):
  contagens, nomes, quadros, fluxo, contratos, casos SEC e TUR, READMEs de bloco e o README. O que ficou incoerente é
  corrigido no mesmo commit.
- Regra do framework nova ou mudada entra, no mesmo commit, no bloco "Regras do framework — uma por etapa" do
  `docs/FRAMEWORK.md` e no modelo `referencia/AGENTS.md`.
- Toda decisão do Matheus é registrada em `docs/decisoes/` antes de qualquer execução que dependa dela; nunca neste
  arquivo nem no CLAUDE.md, que só mudam quando uma regra muda. Antes de perguntar, consulte `docs/decisoes/`.
- Plano de mudança grande: texto inteiro em `docs/plans/`, aprovado antes de executar. Feito, com prova, em
  `docs/historico.md`; em aberto, em `docs/pendencias.md`.
- O repositório do Framework Chatbot é do Matheus e não é editado a partir daqui; só lido.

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

## Segredos

- Nunca ler `.env.keys` nem imprimir segredo; nenhum token ou chave entra em documento, exemplo ou commit.

## Onde está cada coisa (abra quando o assunto aparecer)

| Assunto | Arquivo |
|---|---|
| O framework inteiro (fonte no repositório) | `docs/FRAMEWORK.md` |
| O framework em partes, gerado | `docs/partes/` |
| Um README por bloco do fluxo | `docs/blocks/` |
| Quadros do canvas e do fluxo | `docs/architecture/diagrams/` |
| Geradores dos quadros | `scripts/diagramas/` |
| Divisão do framework em partes | `scripts/dividir_framework.py` |
| Implementação de referência e modelo de projeto | `referencia/` |
| Modelo das instruções que todo projeto copia | `referencia/AGENTS.md` |
| Planos de mudança do framework | `docs/plans/` |
| Decisões do Matheus, uma por arquivo, com data e motivo | `docs/decisoes/` |
| Mudanças concluídas, com data e commit | `docs/historico.md` |
| O que está em aberto | `docs/pendencias.md` |
| Regras que valem só para uma parte do repositório | `.claude/rules/` |

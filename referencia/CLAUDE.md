@AGENTS.md

## Claude Code

- As regras do repositório estão no AGENTS.md, importado acima: valem para todos os agentes e são a fonte única.
- Este arquivo só traz o que é do Claude Code. Junto com o AGENTS.md, até 200 linhas.
- As travas rodam como hooks (`.claude/settings.json`): no início da sessão mostram o passo ativo; edição fora do
  passo, mudança no plano, nas instruções e em `.claude/`, leitura de `.env.keys` e comandos que contornam trava são
  bloqueados. Bloqueio não se contorna: explique na conversa.
- `.claude/rules/` traz regras por caminho: o Claude Code carrega cada uma quando você lê ou edita os arquivos dela.

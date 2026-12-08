# Planos

Um arquivo por plano aprovado, com o texto inteiro: `AAAA-MM-DD-<nome>.md`.

- O `docs/plano-ativo.json` aponta o plano em execução (campo `plano`) e traz os passos que as travas leem.
- Plano mudou: o Matheus aprova a mudança, ela entra no arquivo do plano com data e no `plano-ativo.json`; só então
  se executa.
- Plano concluído fica aqui como registro; não volta para o AGENTS.md nem para o CLAUDE.md.
- Também moram aqui o `gate-0.md` (gate da Etapa 0, assinado) e o `handoff.md` (onde o trabalho parou, atualizado ao
  fim de cada sessão).

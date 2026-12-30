# Base documentada antes do modelo de dados; árvore do projeto; mudança de plano; framework no projeto

**Data:** 30/12/2026
**Quem decidiu:** Matheus Pereira Ribeiro
**Complementa:** `2026-12-29-modelo-de-dados-auditoria-e-arvore.md`, que continua valendo.

## Decisão

1. **Toda ideia vinda da prática é confrontada com fonte antes de virar regra.** O que o Matheus observa nas
   construções dele é o ponto de partida. Antes de entrar no framework, cada ponto é conferido contra material
   documentado, provado e de vários autores, e o framework registra o que a fonte confirma, o que ela ajusta e o que
   não foi adotado. O exemplo de modelo de dados da referência é só exemplo: os princípios vêm das fontes.
2. **O plano de 29/12 é substituído.** Entra um passo de base documentada antes do modelo de dados. Plano novo:
   `docs/plans/2026-12-30-base-documentada-dados-auditoria-e-arvore.md`.
3. **Árvore do projeto:**
   - banco em `db/`, com `migrations/` dentro; migrações em arquivos SQL numerados, sem ferramenta a mais;
   - testes em `tests/`, que é a pasta de regressão;
   - avaliação em `docs/evals/`; `docs/quality/` sai do texto;
   - `README.md` e `.gitignore` obrigatórios na raiz; `.venv` só na máquina, listado no `.gitignore`;
   - o pytest é configurado no `pyproject.toml`; a árvore recusa um `pytest.ini` ao lado dele.
4. **Plano que muda não é editado: é substituído.** O plano novo vai para arquivo novo, o antigo fica em
   `docs/plans/` marcado como substituído, e a trava passa a apontar para o novo. O mesmo vale para as orientações
   que dependem do plano. O agente de código tem de saber, no início da sessão, qual plano vale.
5. **Todo projeto traz o framework dentro da árvore, para consulta.** Em partes, com a versão de origem registrada,
   aberto quando o assunto aparece; não é carregado em toda sessão.
6. **Três ajustes pedidos pelas fontes:**
   - cada tabela do modelo de dados traz quem decide sobre o dado (o dono, do negócio) e quem o mantém no dia a dia;
   - além do alcance, o dado é conferido quanto à validade (único, preenchido, dentro do permitido, com referência
     que existe) e quanto a estar em dia;
   - a auditoria tem critério escrito, e o registro dela é gravado só pelo comando e protegido pela trava.

## Por quê

O framework existe para o projeto se desenvolver do jeito certo: estrutura alinhada, código limpo, pastas organizadas
e a trava segurando o agente de código no plano. Regra tirada só de um caso vira remendo de outro tipo. Projeto real
também muda no meio, e sem regra para isso o agente se perde entre o plano antigo e o novo.

## Fontes consultadas em 30/12/2026

| Tema | Fonte |
|---|---|
| Cada fato em um lugar | Kleppmann, [Designing Data-Intensive Applications, parte III](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781491903063/part03.html): sistema de registro e dado derivado |
| Dono e responsável pelo dado | Governo do Reino Unido, [Data Ownership in Government](https://www.gov.uk/government/publications/essential-shared-data-assets-and-data-ownership-in-government/data-ownership-in-government-html); NIST, [glossário: information owner](https://csrc.nist.gov/glossary/term/information_owner). O DAMA-DMBOK é pago e não foi lido |
| Como a IA recebe o dado | PostgreSQL, [Views](https://www.postgresql.org/docs/18/tutorial-views.html); Anthropic, [Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents); dbt Labs, [Semantic Layer vs. Text-to-SQL: 2026 Benchmark Update](https://docs.getdbt.com/blog/semantic-layer-vs-text-to-sql-2026) (fornecedor); Sequeda e outros, [arXiv 2311.07509](https://arxiv.org/abs/2311.07509) |
| Qualidade do dado | PostgreSQL, [Constraints](https://www.postgresql.org/docs/18/ddl-constraints.html); dbt, [Add data tests to your DAG](https://docs.getdbt.com/docs/build/data-tests) e [Data quality dimensions](https://www.getdbt.com/blog/data-quality-dimensions) (fornecedor) |
| Banco que evolui | Fowler e Sadalage, [Evolutionary Database Design](https://www.martinfowler.com/articles/evodb.html) |
| Teste com conversas reais | Langfuse, [Datasets](https://langfuse.com/docs/evaluation/experiments/datasets) e [Golden dataset evaluation](https://langfuse.com/resources/engineering/golden-dataset-evaluation) |
| Verificação antes de publicar | NIST, [SP 800-218 (SSDF 1.1)](https://doi.org/10.6028/NIST.SP.800-218), práticas PO.3, PO.4, PW.4, PW.7 e PW.8; NIST, [IR 8397](https://nvlpubs.nist.gov/nistpubs/ir/2021/NIST.IR.8397.pdf). A parte de inventário de componentes e proveniência (PS.3) não foi adotada |
| Estrutura do projeto | pytest, [Good Integration Practices](https://docs.pytest.org/en/stable/explanation/goodpractices.html) e [Configuration](https://docs.pytest.org/en/latest/customize.html); PyPA, [src layout vs flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/); Python, [venv](https://docs.python.org/3/library/venv.html) |
| Contexto do agente de código e trava | Anthropic, [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) e [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents); Claude Code, [Memory](https://code.claude.com/docs/en/memory) e [Best practices](https://code.claude.com/docs/en/best-practices) |
| Decisão e plano que mudam | Nygard, [Documenting Architecture Decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions); Fowler, [Architecture Decision Record](https://www.martinfowler.com/bliki/ArchitectureDecisionRecord.html); GitHub, [Spec Kit: Spec Persistence Models](https://github.github.com/spec-kit/concepts/spec-persistence.html) |

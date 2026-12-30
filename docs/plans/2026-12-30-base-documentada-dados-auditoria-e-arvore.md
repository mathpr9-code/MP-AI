# Base documentada, modelo de dados, auditoria, árvore do projeto e mudança de plano

**Estado:** aprovado pelo Matheus em 30/12/2026. Fase 2 entregue em 30/12; aguarda o portão dela.
**Substitui:** `2026-12-29-modelo-de-dados-auditoria-e-arvore.md`.
**Decisões:** `docs/decisoes/2026-12-29-modelo-de-dados-auditoria-e-arvore.md` e
`docs/decisoes/2026-12-30-base-documentada-arvore-e-mudanca-de-plano.md`.
Ponto de partida: commit `cc907ab`. Cada fase tem um portão; a seguinte só começa depois dele.

## O que mudou em relação ao plano de 29/12

| Mudança | Motivo |
|---|---|
| Fase nova, antes de qualquer código: base documentada | O modelo de dados da referência tinha sido desenhado a partir do relato do Matheus e do critério do agente, sem fonte |
| Árvore com `README.md`, `.gitignore`, `.venv` fora do Git, `db/migrations/`, `tests/` como regressão, pytest no `pyproject.toml` | Decisões do Matheus de 30/12 |
| Dono e responsável por tabela; validade e atualidade do dado; registro de auditoria protegido | Ajustes pedidos pelas fontes |
| Regra de mudança de plano e framework dentro do projeto | Pedidos do Matheus de 30/12 |
| Correção do núcleo quando falta só o atributo pedido | Defeito achado ao ligar o Investigar a dado de verdade |

## Fase 1 — Registro

Decisão de 30/12, este plano, o plano de 29/12 marcado como substituído e a linha de `docs/pendencias.md`.

## Fase 2 — Base documentada

Entregável: documento do projeto com um princípio por linha: o que o Matheus observou, o que a fonte afirma (com
link e data), o resultado (confirma, ajusta ou não adotado) e onde isso entra no framework. Entregue em 30/12 como documento do
projeto (`claude/16-base-documentada-principios.md`), com os onze princípios confrontados.

| # | Princípio | Fonte principal | Situação |
|---|---|---|---|
| P1 | Cada fato mora em um lugar só; o resto é derivado | Kleppmann | Confrontado |
| P2 | Todo dado tem quem decide (dono) e quem mantém (responsável), pelo nome | Governo do Reino Unido; NIST | Confrontado; ajusta: dois papéis |
| P3 | A IA lê por um contrato de leitura, não pelas tabelas | PostgreSQL; Anthropic; dbt Labs; Sequeda e outros | Confrontado; parte por analogia |
| P4 | O que não foi modelado a IA não responde: o alcance é testado | dbt Labs | Confrontado |
| P5 | O dado é conferido: único, preenchido, dentro do permitido, com referência que existe e em dia | dbt; PostgreSQL | Confrontado; ajusta: a validade é restrição do banco |
| P6 | O banco evolui por migração versionada junto com o código | Fowler e Sadalage | Confrontado; ajusta: o modelo da Etapa 0 é o primeiro, não o definitivo |
| P7 | Teste com conversas reais; o conjunto cresce a partir das falhas; teste de regressão é mantido | Langfuse; NIST | Confrontado |
| P8 | Verificação com critério escrito e evidência coletada pela ferramenta e protegida | NIST | Confrontado |
| P9 | Código em `src/`, testes fora dele, uma configuração só, ambiente virtual fora do Git | pytest; PyPA; Python | Confrontado |
| P10 | Instrução é contexto e é finita; o que tem de bloquear é trava; o framework é consultado quando o assunto aparece | Anthropic; Claude Code | Confrontado |
| P11 | Decisão e plano aceitos não são editados: são substituídos, e o histórico fica | Nygard; Fowler; GitHub Spec Kit | Confrontado |

**Portão:** o Matheus aprova os princípios. Princípio reprovado sai do plano.

## Fase 3 — Referência (`referencia/`), caso antes do código

Exemplo genérico de clínica; nada de cliente real. O que já foi escrito antes da revisão (leitura do banco, teste de
alcance, registro de rodada, comando de auditoria, conferência da árvore) está fora do repositório e é conferido
contra os princípios aprovados: o que não tiver base sai ou muda.

1. **Modelo de dados de exemplo** (P1, P2, P6). `db/migrations/0001_modelo.sql` e `docs/data/modelo.md`: o dono, o
   que fica debaixo dele, o item dividido por dois donos, o que varia por contexto. Por tabela: que fato responde,
   quem decide e quem mantém.
2. **Leitura por atributo** (P3). `src/mp_agent/dados.py` implementa a `Fonte` que o núcleo já recebe; a IA lê a
   visão de leitura, nunca as tabelas; todo fato sai com a origem. SQLite em memória na prova; Postgres no projeto.
3. **Teste de alcance** (P4). Todo tipo de assunto da IA chega ao dado; todo dado tem tipo de assunto que o alcance;
   nenhum fato em dois lugares; nenhum fato sem dono ou sem origem.
4. **Qualidade do dado** (P5). Validade pelas restrições do próprio banco (chave, não nulo, valor permitido,
   referência), com um teste que confere que elas existem; atualidade por data da última atualização e prazo de
   validade em cada fato, com fato vencido tratado como lacuna.
5. **Registro da rodada** (P7). `replay.py` e `medir_traducao.py` gravam em `docs/evals/rodadas/` o commit, a base,
   os casos lidos, rodados e pulados, e as divergências. Caso pulado reprova a rodada.
6. **Auditoria em um comando** (P8). `scripts/auditar.py`: bibliotecas instaladas iguais ao `requirements.txt` e
   `pip check`; `pytest` inteiro; `ruff`; `bandit` com severidade média e alta; `pip-audit`; conferências das
   instruções, do passo e da árvore; prova de bloqueio; replay das conversas reais quando o plano as declara. Os
   critérios ficam escritos em `docs/auditorias/CRITERIOS.md`. Tudo verde: grava o registro em `docs/auditorias/`.
   A trava protege a pasta: só o comando grava.
7. **Go-live (T5).** Só com registro de auditoria do commit que sobe; depois dele só podem ter mudado os registros.
8. **Árvore do projeto** (P9). `scripts/conferir_arvore.py` e teste na T4: raiz e `docs/` só com o previsto;
   `README.md`, `.gitignore` e as pastas obrigatórias presentes; pasta obrigatória vazia leva `.gitkeep`; `.venv`
   e caches ficam no `.gitignore`; `pytest.ini` ao lado de `pyproject.toml` é recusado. O que for só do projeto
   entra em `arvore_do_projeto`, no plano ativo.
9. **Mudança de plano** (P11). O plano citado em `docs/plano-ativo.json` não pode estar marcado como substituído;
   o início da sessão mostra o plano que vale e, quando houver, o que ele substituiu; a T4 confere que todo plano
   substituído aponta para um arquivo que existe.
10. **Framework no projeto** (P10). `docs/framework/` com as partes e um arquivo de versão (commit do MP-AI de
    origem); o `AGENTS.md` aponta para lá; a conferência das instruções recusa a pasta sem a versão.
11. **Início da sessão.** Avisa quando falta biblioteca do `requirements.txt` ou a versão é outra.
12. **Correção do núcleo.** Quando o assunto tem dado mas falta o atributo pedido, hoje a lacuna é registrada e o
    agente pergunta se o cliente quer algo mais. Passa a valer o que o framework já diz para dado ausente: aviso e
    equipe. Caso na suíte de erros antes da correção.
13. `requirements.txt` ganha `pip-audit` com versão fixa. `conferir_passo.py` aceita, em correção de arquitetura,
    caso em `tests/test_arquitetura.py`. A referência ganha `.gitignore`.

**Portão:** o Matheus vê o modelo de exemplo, as saídas dos testes (vermelho e verde), um registro de rodada e a
saída da auditoria, e aprova.

## Fase 4 — Texto normativo (`docs/FRAMEWORK.md` e Notion, no mesmo dia)

Edições pontuais. A seção 3 do README não muda.

| Seção | Mudança |
|---|---|
| Etapa 0: "A sequência", "Detalhe de cada passo" e "Ordem" | Passo novo depois do mapa de dados: modelo de dados |
| Seção nova, depois de "Mapa de dados" | "Modelo de dados — a árvore do cliente no banco", escrita a partir dos princípios P1 a P6, com as fontes |
| "O pacote do cliente" | `fonte` vira endereço no modelo |
| Investigar: "A árvore por assunto" e "Contrato de evidência" | Leitura do modelo, origem do fato, alcance, fato vencido |
| "Entregáveis obrigatórios da Etapa 0" e "Gate da Etapa 0" | Modelo de dados, alcance, qualidade, auditoria, árvore, framework no projeto; a contagem de entregáveis muda onde é citada |
| "Regras do framework — uma por etapa" e `referencia/AGENTS.md` | Sem regra nova se couber nas atuais: Investigar, 15, 16 e 17. Limite de 200 linhas conferido |
| "Travas — passo 0.5b" | T4 com alcance, qualidade, árvore e plano substituído; T5 com o registro de auditoria |
| "Organização das instruções — passo 0.5" | Seção nova: "Quando o plano muda", com o passo a passo para o Matheus e para o agente |
| "Repositório" e "Setup do repositório" | A árvore do projeto, uma só; o framework em `docs/framework/`; `ruff` nos três trechos que o omitem |
| "Memória e estado" e "Estado" | As tabelas do próprio agente apontam para o modelo |
| Evals: "Suíte de erros", "Os dois testes" e "Teste de conversa" | Replay obrigatório quando há conversas; registro da rodada |
| Deploy: "Go-live" | Auditoria como primeiro item |
| "Como usar este documento" | Regra: ideia da prática é confrontada com fonte antes de virar regra |
| Fontes | As fontes da decisão de 30/12, com data |
| README da raiz (fora da seção 3), `referencia/README.md`, `docs/blocks/` do Investigar, quadros | O que cada um precisa refletir |

**Portão:** o Matheus aprova o texto das seções novas e a árvore antes de as demais serem tocadas.

## Fase 5 — Fechamento

Releitura do `docs/FRAMEWORK.md` inteiro; `python scripts/dividir_framework.py`; `pytest` em `referencia/`;
`docs/historico.md` e `docs/pendencias.md`; commit citando este plano.

## Fase 6 — Materiais dos projetos

1. Página do Notion "Regenerar as instruções de um projeto de IA": os tópicos novos no roteiro de alinhar ao
   framework.
2. Pedido para o Framework Chatbot, como arquivo.
3. Orientação para os projetos abertos, em um documento só.

## Fora deste plano

- Modelar ou migrar o banco de qualquer cliente: é passo do plano ativo de cada projeto.
- Inventário de componentes e proveniência de cada versão (NIST PS.3).
- Equivalente das conferências em projeto TypeScript: cada projeto troca as linhas pelas do seu stack.

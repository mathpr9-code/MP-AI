# Modelo de dados, teste com conversas reais, auditoria antes do deploy e árvore única

**Substituído por `2026-12-30-base-documentada-dados-auditoria-e-arvore.md` em 30/12/2026.** Aprovado pelo Matheus em
30/12 e substituído no mesmo dia, antes de qualquer commit de execução: faltava a base documentada do modelo de dados.
Fica aqui como registro; não é mais o plano que vale.

**Estado:** substituído. Decisão: `docs/decisoes/2026-12-29-modelo-de-dados-auditoria-e-arvore.md`.
Ponto de partida: commit `4905ae4`. Cada fase tem um portão; a seguinte só começa depois dele.

## O que existe hoje e o que falta

| Ponto | Já existe | Falta |
|---|---|---|
| Dados | Mapa de dados (inventário das fontes); tecnologia por tipo de estado; onde o banco fica; pacote do cliente com `fonte` por tipo de assunto | O modelo: dono, itens, atributos, onde mora cada fato e como é lido. Sem passo na Etapa 0, sem entregável, sem pasta de migrações, sem teste |
| Investigar | Árvore por assunto; ponta só fecha com fato da fonte, filtrado por atributo; lacuna de cobertura vira alerta em produção | A `fonte` é só um nome; dado que falta só aparece em produção |
| Teste com conversas reais | `scripts/replay.py`, `medir_traducao.py` e o formato do gold set, como estrutura opcional | Obrigação quando o cliente tem conversas; registro da rodada (`docs/evals/rodadas/` está vazia) |
| Auditoria | T3 no commit: `pytest`, `bandit -lll`, `ruff`, conferências e prova de bloqueio; T5 go-live por estado | Um comando único antes do deploy; dependências; bibliotecas instaladas; registro da auditoria exigido no go-live |
| Árvore | "Estrutura mínima" em "Setup do repositório" | Texto e referência divergem (`docs/quality/` no texto, `docs/evals/` na referência e no gate); nenhum teste recusa o que está fora |

Incoerências já vistas, corrigidas na Fase 3: três trechos de "Repositório" e "Setup do repositório" listam as bibliotecas sem o `ruff`; a
pasta vazia `referencia/docs/evals/rodadas/` não vai para o Git e, em clone novo, 1 dos 65 testes falha.

## Fase 1 — Registro

Decisão e este plano no repositório; linha em `docs/pendencias.md`.

## Fase 2 — Referência (`referencia/`), caso antes do código

Exemplo genérico, o mesmo do framework (clínica com serviços); nada de cliente real.

1. **Modelo de dados de exemplo.** `db/migrations/0001_modelo.sql` e `docs/data/modelo.md`: o dono (profissional),
   o que fica debaixo dele (serviço, a quem se destina, preço, duração), serviço dividido por dois donos, e uma
   regra por tabela: quem atualiza e qual fato ela responde. Cada fato em um lugar só.
2. **Leitura por atributo.** `src/mp_agent/dados.py` implementa a `Fonte` que o núcleo já recebe: entra tipo de
   assunto, chaves e atributo; sai o fato com a origem (tabela e linha). O Investigar não muda; passa a ter uma
   fonte de verdade em vez da fonte simulada. Roda em SQLite em memória (biblioteca padrão), para a prova não
   depender de servidor; no projeto, Postgres.
3. **Teste de alcance (T4).** Em `tests/test_arquitetura.py`: toda `fonte` do pacote existe no modelo; todo tipo de
   assunto com destino `ia` devolve fato para cada atributo que declara; todo fato tem dono e origem; nenhum fato
   repetido em dois lugares. Caso vermelho primeiro: um atributo declarado sem dado.
4. **Registro da rodada.** `replay.py` e `medir_traducao.py` gravam `docs/evals/rodadas/<data>-<nome>.json`:
   commit, identificação da base, casos lidos, rodados e pulados, divergências. Caso pulado reprova a rodada.
5. **Auditoria em um comando.** `scripts/auditar.py`, com árvore de trabalho limpa:
   bibliotecas instaladas iguais ao `requirements.txt` e `pip check`; `pytest` inteiro (suíte de erros incluída);
   `ruff check`; `bandit -ll` em `src` e `scripts`; `pip-audit -r requirements.txt`; `conferir_instrucoes.py`;
   `conferir_passo.py`; prova de bloqueio; rodada de replay registrada para o commit, quando o plano ativo diz que
   o cliente tem conversas. Grava `docs/auditorias/<data>-<commit>.json`. Qualquer item vermelho: sem registro.
6. **Go-live (T5).** O deploy só segue com registro de auditoria do commit que sobe; depois dele só podem ter
   mudado os registros (`docs/auditorias/` e os `sempre_editaveis`).
7. **Início da sessão.** `inicio.sh` avisa quando falta biblioteca do `requirements.txt` ou a versão é outra.
8. **Árvore.** Teste em `tests/test_arquitetura.py` com a lista de pastas e arquivos da raiz permitidos e os
   obrigatórios; pasta obrigatória vazia leva `.gitkeep`. `conferir_passo.py` passa a aceitar, em passo de
   correção de arquitetura, caso em `tests/test_arquitetura.py`.
9. `requirements.txt` ganha `pip-audit` com versão fixa. O hook de commit não muda.

**Portão:** o Matheus vê o modelo de exemplo, a saída do teste de alcance (vermelho e verde), um registro de rodada
e a saída do `auditar.py`, e aprova.

## Fase 3 — Texto normativo (`docs/FRAMEWORK.md` e Notion, no mesmo dia)

Edições pontuais. A seção 3 do README não muda.

| Seção | Mudança |
|---|---|
| Etapa 0, "A sequência", "Detalhe de cada passo" e "Ordem" | Passo novo depois do mapa de dados: modelo de dados, com entrada, saída e quem aprova |
| Seção nova, logo depois de "Mapa de dados" | "Modelo de dados — a árvore do cliente no banco": como achar o dono; o que fica debaixo dele; preço e o que varia por contexto; item dividido; quem atualiza; migrações; como a informação chega à IA; o que não fazer (fato em dois lugares, texto livre onde cabe coluna) |
| "O pacote do cliente" (`respostas.yaml`) | `fonte` passa a ser endereço no modelo |
| Investigar, "A árvore por assunto" e "Contrato de evidência" | A pergunta "que informações eu tenho" lê o modelo; evidência com origem; teste de alcance |
| "Contrato por etapa", linha do Investigar | Modelo de dados como entrada |
| "Entregáveis obrigatórios da Etapa 0" e "Gate da Etapa 0" | Entregável e itens novos: modelo de dados, teste de alcance, auditoria, árvore. A contagem de entregáveis muda em todo lugar que a cita |
| "Regras do framework — uma por etapa" e `referencia/AGENTS.md` | Sem regra nova se couber nas atuais: a do Investigar (modelo e alcance), 15 (go-live com auditoria), 16 (stack e auditoria), 17 (árvore). Limite de 200 linhas conferido |
| "Travas — passo 0.5b" | T4 ganha alcance e árvore; T5 ganha o registro de auditoria |
| "Repositório" e "Setup do repositório" | Árvore única, com `db/`, `docs/data/`, `docs/evals/` e `docs/auditorias/`; some a divergência de nomes; `ruff` nos três trechos |
| "Memória e estado" e "Estado" | As tabelas do próprio agente (conversa, assunto, ponta, expectativa, envio, registro do turno, alertas) apontam para o modelo |
| Evals: "Suíte de erros", "Os dois testes" e "Teste de conversa" | Replay obrigatório quando há conversas; registro da rodada; rodada sem registro não conta |
| Deploy, "Go-live" | Auditoria como primeiro item da lista |
| Fontes | pip-audit, pip check e Bandit, com data |
| README da raiz (fora da seção 3), `referencia/README.md`, `docs/blocks/` do Investigar, quadros | O que cada um precisa refletir; quadros regenerados pelos geradores se o texto deles mudar |

**Portão:** o Matheus aprova o texto da seção nova e a árvore única antes de as demais seções serem tocadas.

## Fase 4 — Fechamento

Releitura do `docs/FRAMEWORK.md` inteiro; `python scripts/dividir_framework.py`; `pytest` em `referencia/`;
`docs/historico.md` e `docs/pendencias.md`; commit citando este plano.

## Fase 5 — Materiais dos projetos

1. Página do Notion "Regenerar as instruções de um projeto de IA": os quatro tópicos novos no roteiro de alinhar ao
   framework.
2. Pedido para o Framework Chatbot, como arquivo, para o Matheus levar ao repositório dele.
3. Orientação para os projetos abertos, em um documento só.

## Decisões que o plano pede ao Matheus

| Decisão | Recomendação |
|---|---|
| Como versionar as migrações | Arquivos SQL numerados em `db/migrations/`, sem ferramenta a mais |
| Nome da pasta de avaliação | `docs/evals/`, que é o que a referência e o gate já usam; `docs/quality/` sai do texto |

## Fora deste plano

- Modelar ou migrar o banco de qualquer cliente: é passo do plano ativo de cada projeto.
- Equivalente das conferências em projeto TypeScript: cada projeto troca as linhas pelas do seu stack, como já faz
  no hook de commit.

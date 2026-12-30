# Modelo de dados — a árvore do cliente no banco

Exemplo da referência: uma clínica fictícia. No projeto, este arquivo é o entregável do passo de modelo de dados da
Etapa 0 e descreve o banco do cliente. O modelo aqui é o primeiro, não o definitivo: depois dele, o banco só muda por
migração nova em `db/migrations/`.

## Princípios

| Princípio | Como aparece aqui |
|---|---|
| Cada fato mora em um lugar só | O preço só existe em `profissional_servico`; a duração, só em `servico` |
| Todo dado tem quem decide e quem mantém | Duas colunas na tabela abaixo, com nome de pessoa ou função |
| A IA lê por um contrato, não pelas tabelas | Visão `fato`: uma linha por fato |
| O que não foi modelado a IA não responde | Teste de alcance, na T4 |
| O dado é válido e está em dia | Restrições do banco; `atualizado_em` e `valido_ate` em todo fato |
| O banco evolui por migração | Arquivos SQL numerados; migração aplicada não é editada |

## A árvore

```txt
profissional (o dono: quem executa)
└── profissional_servico (o que ela faz e por quanto)
    └── servico (o que a clínica oferece, por público)
```

Serviço dividido por duas profissionais: uma linha em `profissional_servico` para cada uma, cada linha com o seu
preço. O que muda com o contexto do pedido (aqui, o público: adulto ou infantil) é uma linha de `servico` por
contexto, com o mesmo `tipo`.

## Tabelas

| Tabela | Que fato responde | Quem decide (dono) | Quem mantém (responsável) |
|---|---|---|---|
| `profissional` | Quem atende e se está atendendo | Gerência da clínica | Recepção |
| `servico` | O que é oferecido, a quem se destina e quanto dura | Gerência da clínica | Recepção |
| `profissional_servico` | Quem faz cada serviço e por quanto | Cada profissional, com aprovação da gerência | Recepção |
| `destaque` | Quais são os itens principais de cada assunto, e em que ordem | Gerência da clínica, na lista levada a ela na Etapa 0 | Quem conduz o projeto |

Sem os dois nomes, a tabela não entra no modelo.

## A leitura da IA

A IA não consulta as tabelas. O Investigar lê a visão `fato`:

| Coluna | O que traz |
|---|---|
| `endereco` | Para onde o pacote do cliente aponta (`servico/limpeza`) |
| `atributo` | O que o cliente pode pedir (`preco`, `duracao`, `profissional`) |
| `dono` | De quem é o fato; `clinica` quando é do negócio e vale para qualquer profissional |
| `contexto` | O que restringe o fato (`adulto`, `infantil` ou `todos`) |
| `valor`, `unidade` | O dado e como apresentá-lo |
| `origem` | Tabela e linha de onde saiu; vai junto com o fato até o registro do turno |
| `atualizado_em`, `valido_ate` | Quando foi atualizado e até quando vale; vazio em `valido_ate` é sem prazo |
| `destaque` | A ordem do fato entre os itens principais do assunto; `0` quando não é item principal |
| `pessoal` | `1` quando o fato é dado de uma pessoa (agendamento, cadastro, pedido); fato pessoal nunca entra no cache de resposta. No exemplo é sempre `0` |

O pacote do cliente liga cada tipo de assunto a um endereço (campo `fonte`). Fato vencido não é dito: o Investigar
registra a lacuna e o assunto vai para a equipe.

O Investigar pergunta o que existe sobre o assunto e cruza com o que o cliente pediu (decisões de 30/12/2026):

| O que o cliente fez | O que sai |
|---|---|
| Pediu um atributo que existe | Só esse fato |
| Perguntou do assunto, sem atributo | Os itens em destaque, na ordem da tabela `destaque`; sem destaque, os primeiros fatos, até o limite do pacote. O resto sai quando perguntado; a IA não devolve uma lista de opções |
| Pediu um atributo que não existe | O que há do assunto, o nome do que falta e a transferência para a equipe; a falta é lacuna de dado |
| Pediu algo cuja resposta muda com o contexto (`adulto` ou `infantil`) ou com o dono do fato (a profissional), sem dizer qual | Uma pergunta por vez, com as opções que a base tem: primeiro o contexto, depois o dono. Dito qual, só o fato dele. Se o cliente já disse, ou o valor do fato é o próprio dono, não há pergunta |
| Repetiu a pergunta já respondida | O mesmo fato de novo, marcado para ser explicado de outro jeito; não é lacuna. Na terceira vez, o assunto vai para a equipe |

Nada é dito fora do que a visão `fato` devolve.

## Cache de resposta

A fala aprovada é guardada e reaproveitada para pergunta recorrente (`src/mp_agent/cache.py`). A chave leva o `id` e a data de atualização (`atualizado_em`) de cada fato da resposta: quando o dado muda, a data muda, a chave muda, e a fala antiga deixa de ser servida. Por isso `atualizado_em` é obrigatório em toda tabela. Fato com `pessoal = 1`, resposta parcial, pergunta repetida e pergunta de esclarecimento não entram no cache.

## O que é conferido

| Conferência | O que recusa | Onde |
|---|---|---|
| Alcance | Tipo de assunto da IA sem endereço ou sem dado; dado sem tipo de assunto que o alcance; fato em dois lugares; fato sem dono ou sem origem; fato vencido | `mp_agent.dados.conferir_alcance`, T4 |
| Restrições | Tabela sem chave primária; coluna que aceita vazio; referência sem chave estrangeira | `mp_agent.dados.conferir_restricoes`, T4 |
| O próprio banco | Duplicado, vazio, valor fora do permitido, referência que não existe | Restrições em `db/migrations/` |

## Como mudar

1. Migração nova, com o próximo número, em `db/migrations/`. Nunca editar uma já aplicada.
2. Atualizar este arquivo e o pacote do cliente no mesmo commit.
3. Rodar `python -m pytest -q`: o alcance e as restrições têm de continuar verdes.

## O que não fazer

- Guardar o mesmo fato em duas tabelas "para facilitar".
- Texto livre onde cabe coluna com valor permitido.
- Dar à IA acesso às tabelas ou a uma visão que devolve tudo.
- Fato sem data de atualização.

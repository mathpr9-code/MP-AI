-- Modelo de dados do cliente (exemplo: clínica fictícia). SQL padrão: roda em Postgres e em SQLite.
-- Princípios (docs/data/modelo.md): cada fato mora em um lugar só; todo dado tem dono e responsável;
-- a validade é restrição do banco; todo fato diz quando foi atualizado e até quando vale;
-- a IA nunca lê as tabelas, lê a visão `fato`.

-- Quem executa. Tudo que varia por pessoa fica debaixo dela.
CREATE TABLE profissional (
    id    TEXT PRIMARY KEY,
    nome  TEXT NOT NULL,
    ativo BOOLEAN NOT NULL DEFAULT TRUE
);

-- O que a clínica oferece. `tipo` é o que o cliente pede; `publico` é o contexto que muda o serviço.
CREATE TABLE servico (
    id            TEXT PRIMARY KEY,
    tipo          TEXT NOT NULL,
    publico       TEXT NOT NULL CHECK (publico IN ('todos', 'adulto', 'infantil')),
    duracao_min   INTEGER NOT NULL CHECK (duracao_min > 0),
    atualizado_em DATE NOT NULL,
    valido_ate    DATE,                          -- vazio: vale até ser trocado
    UNIQUE (tipo, publico)
);

-- Quem faz o quê e por quanto. Serviço dividido por duas pessoas: uma linha para cada uma.
-- O preço mora aqui e só aqui.
CREATE TABLE profissional_servico (
    profissional_id TEXT NOT NULL REFERENCES profissional (id),
    servico_id      TEXT NOT NULL REFERENCES servico (id),
    preco_centavos  INTEGER NOT NULL CHECK (preco_centavos >= 0),
    atualizado_em   DATE NOT NULL,
    valido_ate      DATE,
    PRIMARY KEY (profissional_id, servico_id)
);

-- A leitura da IA: uma linha por fato, com endereço, atributo, dono, contexto, origem e validade.
-- O pacote do cliente aponta para `endereco`; o Investigar pede por `atributo`.
CREATE VIEW fato AS
SELECT 'servico/' || s.tipo AS endereco, 'preco' AS atributo, ps.profissional_id AS dono, s.publico AS contexto,
       CAST(ps.preco_centavos AS TEXT) AS valor, 'centavos' AS unidade,
       'profissional_servico#' || ps.profissional_id || '/' || s.id AS origem,
       ps.atualizado_em AS atualizado_em, ps.valido_ate AS valido_ate
  FROM profissional_servico ps
  JOIN servico s ON s.id = ps.servico_id
  JOIN profissional p ON p.id = ps.profissional_id
 WHERE p.ativo
UNION ALL
SELECT 'servico/' || s.tipo, 'profissional', ps.profissional_id, s.publico,
       p.nome, 'nome',
       'profissional_servico#' || ps.profissional_id || '/' || s.id,
       ps.atualizado_em, ps.valido_ate
  FROM profissional_servico ps
  JOIN servico s ON s.id = ps.servico_id
  JOIN profissional p ON p.id = ps.profissional_id
 WHERE p.ativo
UNION ALL
SELECT 'servico/' || s.tipo, 'duracao', 'clinica', s.publico,
       CAST(s.duracao_min AS TEXT), 'minutos',
       'servico#' || s.id,
       s.atualizado_em, s.valido_ate
  FROM servico s;

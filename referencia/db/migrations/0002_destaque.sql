-- Itens principais de cada assunto, definidos com o cliente na Etapa 0 (decisão de 30/12/2026).
-- Quando o cliente pergunta do assunto sem pedir um atributo, a IA diz estes, nesta ordem; o resto sai quando perguntado.
-- A ordem mora aqui e só aqui: não fica no prompt nem no pacote do cliente.
CREATE TABLE destaque (
    endereco      TEXT NOT NULL,                 -- o assunto, como na visão `fato` (ex.: servico/clareamento)
    atributo      TEXT NOT NULL,
    ordem         INTEGER NOT NULL CHECK (ordem > 0),
    atualizado_em DATE NOT NULL,
    PRIMARY KEY (endereco, atributo),
    UNIQUE (endereco, ordem)
);

-- A visão `fato` passa a dizer a ordem de destaque de cada fato (0 = não é item principal).
-- Migração aplicada não é editada: a leitura de 0001 vira `fato_base`, e `fato` é recriada por cima dela.
DROP VIEW fato;

CREATE VIEW fato_base AS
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

CREATE VIEW fato AS
SELECT b.endereco, b.atributo, b.dono, b.contexto, b.valor, b.unidade, b.origem, b.atualizado_em, b.valido_ate,
       COALESCE(d.ordem, 0) AS destaque
  FROM fato_base b
  LEFT JOIN destaque d ON d.endereco = b.endereco AND d.atributo = b.atributo;

-- A visão `fato` passa a dizer se o fato é dado pessoal (decisão do cache de resposta, 30/12/2026).
-- Fato pessoal nunca entra no cache de resposta. No exemplo não há dado pessoal: a coluna vale 0 em toda linha.
-- Projeto que guarda dado de pessoa (agendamento, cadastro, pedido) marca 1 na linha da visão que o traz.
DROP VIEW fato;

CREATE VIEW fato AS
SELECT b.endereco, b.atributo, b.dono, b.contexto, b.valor, b.unidade, b.origem, b.atualizado_em, b.valido_ate,
       COALESCE(d.ordem, 0) AS destaque,
       0 AS pessoal
  FROM fato_base b
  LEFT JOIN destaque d ON d.endereco = b.endereco AND d.atributo = b.atributo;

-- Dados de exemplo da clínica fictícia. Só para a referência e os testes; projeto real não tem este arquivo.
INSERT INTO profissional (id, nome, ativo) VALUES
    ('ana', 'Ana', TRUE),
    ('bia', 'Bia', TRUE),
    ('caio', 'Caio', FALSE);

INSERT INTO servico (id, tipo, publico, duracao_min, atualizado_em) VALUES
    ('limpeza_adulto', 'limpeza', 'adulto', 40, '2026-12-01'),
    ('limpeza_infantil', 'limpeza', 'infantil', 30, '2026-12-01'),
    ('clareamento', 'clareamento', 'adulto', 60, '2026-12-01');

-- limpeza_adulto é dividida por Ana e Bia, cada uma com o seu preço.
INSERT INTO profissional_servico (profissional_id, servico_id, preco_centavos, atualizado_em) VALUES
    ('ana', 'limpeza_adulto', 18000, '2026-12-01'),
    ('bia', 'limpeza_adulto', 16000, '2026-12-01'),
    ('bia', 'limpeza_infantil', 12000, '2026-12-01'),
    ('ana', 'clareamento', 90000, '2026-12-01'),
    ('caio', 'clareamento', 80000, '2026-12-01');

-- Itens principais, definidos com o cliente: do clareamento, primeiro o preço e depois a duração.
INSERT INTO destaque (endereco, atributo, ordem, atualizado_em) VALUES
    ('servico/clareamento', 'preco', 1, '2026-12-30'),
    ('servico/clareamento', 'duracao', 2, '2026-12-30');

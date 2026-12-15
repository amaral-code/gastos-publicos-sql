-- Base das regras: as compras com data, cada uma com o limite de pequeno
-- vulto do dia em que aconteceu (NULL antes de 1/12/2023).
-- Sigilosas e saques ficam fora: não têm data ou não têm fornecedor.
CREATE VIEW compra AS
SELECT
    t.competencia,
    t.linha,
    t.unidade_gestora,
    t.portador,
    t.favorecido,
    f.tipo AS tipo_favorecido,
    tt.internacional,
    t.data,
    t.valor,
    l.limite
FROM transacao t
JOIN tipo_transacao tt ON tt.id = t.tipo AND tt.natureza = 'compra'
JOIN favorecido f ON f.id = t.favorecido
LEFT JOIN limite_pequeno_vulto l ON t.data BETWEEN l.vigente_de AND l.vigente_ate;

-- Pergunta: onde aparece compra dividida no mesmo dia para caber no limite?
-- Por que importa: é a irregularidade mais citada pela CGU e pelo TCU no
-- uso do cartão. Duas notas de R$ 2.000 no mesmo fornecedor e no mesmo dia
-- são, na prática, uma compra de R$ 4.000.
-- Técnica: a regra R2 (camadas/20_sinais.sql), agregada por unidade. A
-- regra já deixa de fora o intermediário de pagamento. R$ mil.
SELECT
    s.unidade_gestora,
    rtrim(left(u.nome, 40)) AS unidade,
    count(*) AS dias_fracionados,
    sum(s.transacoes) AS compras,
    round(sum(s.valor) / 1e3, 1) AS valor,
    count(DISTINCT s.favorecido) AS fornecedores
FROM sinal_fracionamento s
JOIN unidade_gestora u ON u.codigo = s.unidade_gestora
GROUP BY s.unidade_gestora, u.nome
ORDER BY dias_fracionados DESC, valor DESC, s.unidade_gestora
LIMIT 12;

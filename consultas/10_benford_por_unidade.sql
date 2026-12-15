-- Pergunta: quais unidades mais se afastam de Benford, comparadas com as outras?
-- Por que importa: compra de cartão tem teto e preço de prateleira, e o
-- conjunto inteiro já sai de Benford por isso. A comparação justa é entre
-- unidades: a que se afasta muito mais do que as outras é a que pede
-- explicação.
-- Técnica: MAD do primeiro dígito por unidade (só unidade com 300 ou
-- mais compras), posição em percentil entre as unidades (percent_rank) e
-- o dígito que mais sobra em cada uma (DISTINCT ON).
WITH mad AS (
    SELECT unidade_gestora, n, mad, conformidade,
           round(100 * percent_rank() OVER (ORDER BY mad))::int AS percentil
    FROM benford_mad(1)
    WHERE unidade_gestora IS NOT NULL
),
sobra AS (
    SELECT DISTINCT ON (unidade_gestora) unidade_gestora, digitos,
           round(100 * (observada - esperada), 1) AS sobra_pp
    FROM benford(1)
    WHERE unidade_gestora IS NOT NULL
    ORDER BY unidade_gestora, observada - esperada DESC
)
SELECT
    m.unidade_gestora,
    rtrim(left(u.nome, 40)) AS unidade,
    m.n AS compras,
    m.mad,
    m.percentil,
    m.conformidade,
    s.digitos AS digito_que_sobra,
    s.sobra_pp
FROM mad m
JOIN sobra s USING (unidade_gestora)
JOIN unidade_gestora u ON u.codigo = m.unidade_gestora
ORDER BY m.mad DESC, m.unidade_gestora
LIMIT 12;

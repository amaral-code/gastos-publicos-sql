-- Pergunta: as compras se amontoam logo abaixo do limite de pequeno vulto?
-- Por que importa: se o teto não influenciasse ninguém, a faixa de 90% a
-- 100% do limite teria mais ou menos tantas compras quanto a de 100% a
-- 110%. Muito mais compras logo abaixo é o desenho de quem ajusta o valor
-- para caber.
-- Técnica: largura da faixa em proporção do limite do dia (o limite muda
-- todo ano), contagem por faixa de 5 pontos percentuais com
-- width_bucket. A razão compara as duas faixas vizinhas ao limite.
WITH faixa AS (
    SELECT width_bucket(valor / limite, 0.70, 1.30, 12) AS faixa, valor
    FROM compra
    WHERE limite IS NOT NULL
      AND valor BETWEEN 0.70 * limite AND 1.30 * limite
)
SELECT
    format('%s%% a %s%%', 65 + 5 * faixa, 70 + 5 * faixa) AS do_limite,
    count(*) AS compras,
    round(sum(valor) / 1e3) AS valor_mil,
    repeat('#', (count(*) / 40)::int) AS barra
FROM faixa
WHERE faixa BETWEEN 1 AND 12
GROUP BY faixa
ORDER BY faixa;

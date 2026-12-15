-- Pergunta: quanto fracionamento escapa da regra do mesmo dia, espalhado em dias seguidos?
-- Por que importa: quem conhece a regra divide a compra em segunda e
-- terça. Se a regra do mesmo dia acha X, esta mostra quanto há além de X.
-- Técnica: ilhas (gaps and islands). Para cada unidade e fornecedor, as
-- compras em ordem de data; uma ilha nova começa quando a distância para
-- a compra anterior passa de 2 dias (LAG, e uma soma acumulada dos
-- começos de ilha vira o número dela). Ilha suspeita: mais de um dia,
-- cada compra dentro do limite e a soma acima dele. "Mesmo dia" aqui
-- conta menos casos que a regra R2: quando há compra no dia seguinte, a
-- ilha engole o dia e passa para "dias seguidos".
WITH ordenada AS (
    SELECT c.unidade_gestora, c.favorecido, c.data, c.valor, c.limite,
           c.data - lag(c.data) OVER w AS distancia
    FROM compra c
    JOIN favorecido f ON f.id = c.favorecido
    WHERE c.tipo_favorecido = 'empresa' AND NOT f.intermediario AND c.limite IS NOT NULL
    WINDOW w AS (PARTITION BY c.unidade_gestora, c.favorecido ORDER BY c.data)
),
numerada AS (
    SELECT *,
           sum(CASE WHEN distancia IS NULL OR distancia > 2 THEN 1 ELSE 0 END)
               OVER (PARTITION BY unidade_gestora, favorecido ORDER BY data
                     ROWS UNBOUNDED PRECEDING) AS ilha
    FROM ordenada
),
ilha AS (
    SELECT unidade_gestora, favorecido, ilha,
           min(data) AS de, max(data) AS ate, count(*) AS compras,
           sum(valor) AS valor, max(valor) AS maior, max(limite) AS limite
    FROM numerada
    GROUP BY unidade_gestora, favorecido, ilha
    HAVING count(*) >= 2 AND max(valor) <= max(limite) AND sum(valor) > max(limite)
)
SELECT
    CASE WHEN de = ate THEN 'mesmo dia' ELSE 'dias seguidos' END AS padrao,
    count(*) AS casos,
    sum(compras) AS compras,
    round(sum(valor) / 1e3) AS valor_mil,
    round(avg(ate - de + 1), 1) AS dias_em_media
FROM ilha
GROUP BY 1
ORDER BY 1 DESC;

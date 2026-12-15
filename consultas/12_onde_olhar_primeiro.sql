-- Pergunta: se um auditor tivesse tempo para dez unidades, quais seriam?
-- Por que importa: cada regra sozinha tem falso positivo. Unidade que
-- aparece em várias regras ao mesmo tempo é onde a chance de achar algo
-- é maior, e é isso que uma fila de auditoria precisa.
-- Técnica: taxa de cada sinal por 100 compras da unidade, convertida em
-- percentil entre as unidades (percent_rank), e a média dos percentis.
-- Percentil e não a taxa crua, para uma regra com taxa alta (fim de
-- semana) não engolir as outras. Fim de semana pesa metade: é o sinal
-- mais fraco. Só unidade com 200 ou mais compras abertas.
WITH base AS (
    SELECT unidade_gestora, count(*) AS compras
    FROM compra
    GROUP BY unidade_gestora
    HAVING count(*) >= 200
),
taxa AS (
    SELECT
        b.unidade_gestora,
        b.compras,
        100.0 * count(*) FILTER (WHERE s.regra = 'acima do limite') / b.compras AS acima,
        100.0 * coalesce(sum(s.transacoes) FILTER (WHERE s.regra = 'fracionamento'), 0) / b.compras AS fracionada,
        100.0 * count(*) FILTER (WHERE s.regra = 'valor atípico') / b.compras AS atipica,
        100.0 * count(*) FILTER (WHERE s.regra = 'fim de semana') / b.compras AS fim_de_semana
    FROM base b
    LEFT JOIN sinal s USING (unidade_gestora)
    GROUP BY b.unidade_gestora, b.compras
),
percentil AS (
    SELECT *,
           percent_rank() OVER (ORDER BY acima) AS p_acima,
           percent_rank() OVER (ORDER BY fracionada) AS p_fracionada,
           percent_rank() OVER (ORDER BY atipica) AS p_atipica,
           percent_rank() OVER (ORDER BY fim_de_semana) AS p_fim_de_semana
    FROM taxa
)
SELECT
    p.unidade_gestora,
    rtrim(left(u.nome, 38)) AS unidade,
    p.compras,
    round(p.acima, 1) AS acima_pct,
    round(p.fracionada, 1) AS fracionada_pct,
    round(p.atipica, 1) AS atipica_pct,
    round(p.fim_de_semana, 1) AS fim_de_semana_pct,
    round(100 * (p_acima + p_fracionada + p_atipica + 0.5 * p_fim_de_semana) / 3.5)::integer AS nota
FROM percentil p
JOIN unidade_gestora u ON u.codigo = p.unidade_gestora
ORDER BY nota DESC, p.unidade_gestora
LIMIT 10;

-- Pergunta: há grupos de unidades ligadas pelos mesmos fornecedores com compras acima do limite ou fracionadas?
-- Por que importa: se o mesmo fornecedor aparece em sinais de várias
-- unidades, o assunto pode ser o fornecedor ou um jeito de comprar do
-- órgão, e não um servidor isolado.
-- Técnica: componente conexo por CTE recursiva (componentes(), em
-- camadas/40_rede.sql), sem fornecedor ligado a mais de 2 unidades (as
-- redes nacionais juntariam tudo). Os 5 maiores grupos, com o órgão que
-- mais aparece em cada um (DISTINCT ON sobre a contagem).
WITH c AS MATERIALIZED (
    SELECT * FROM componentes(2)
),
tamanho AS (
    SELECT componente,
           count(*) FILTER (WHERE no LIKE 'ug:%') AS unidades,
           count(*) FILTER (WHERE no LIKE 'cnpj:%') AS fornecedores
    FROM c
    GROUP BY componente
),
por_orgao AS (
    SELECT DISTINCT ON (c.componente) c.componente, os.nome AS orgao, count(*) AS unidades_do_orgao
    FROM c
    JOIN unidade_gestora u ON 'ug:' || u.codigo = c.no
    JOIN orgao o ON o.codigo = u.orgao
    JOIN orgao_superior os ON os.codigo = o.superior
    GROUP BY c.componente, os.nome
    ORDER BY c.componente, count(*) DESC, os.nome
)
SELECT
    row_number() OVER (ORDER BY t.unidades DESC, t.fornecedores DESC, t.componente) AS grupo,
    t.unidades,
    t.fornecedores,
    rtrim(left(p.orgao, 40)) AS orgao_mais_comum,
    p.unidades_do_orgao
FROM tamanho t
JOIN por_orgao p USING (componente)
ORDER BY grupo
LIMIT 5;

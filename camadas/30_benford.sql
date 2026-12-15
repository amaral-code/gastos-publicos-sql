-- Lei de Benford: em muitos conjuntos de valores que crescem por
-- multiplicação, o primeiro dígito d aparece com frequência
-- log10(1 + 1/d): 30,1% começam com 1 e só 4,6% com 9. Valor inventado
-- ou ajustado à mão costuma fugir disso.
--
-- O teste é o MAD de Nigrini (desvio absoluto médio entre a proporção
-- observada e a esperada), com os limites do livro dele (Benford's Law,
-- 2012): no primeiro dígito, até 0,006 é conformidade próxima, até 0,012
-- aceitável, até 0,015 marginal e acima disso não conformidade. Nos dois
-- primeiros dígitos (10 a 99): 0,0012, 0,0018 e 0,0022.
--
-- O qui-quadrado não é usado para decidir: com centenas de milhares de
-- valores ele rejeita qualquer desvio, por menor que seja.
--
-- Limite do teste aqui: compra de cartão tem teto (o limite de pequeno
-- vulto) e preço de prateleira (R$ 25,00, R$ 39,90). As duas coisas puxam
-- a distribuição para longe de Benford sem fraude nenhuma. Por isso a
-- comparação que vale é entre unidades, e não contra o 0 absoluto.

-- os primeiros dígitos significativos: 1.234,56 -> 1 ou 12; 0,04 -> 4.
-- Por texto de propósito: floor(log(1000)) em numeric pode dar 2,999...
-- e errar a casa. NULL quando o valor não tem dígitos suficientes.
CREATE FUNCTION primeiros_digitos(valor numeric, quantos integer) RETURNS integer
LANGUAGE sql IMMUTABLE STRICT PARALLEL SAFE
RETURN CASE
    WHEN valor > 0 AND length(ltrim(replace(valor::text, '.', ''), '0')) >= quantos
    THEN left(ltrim(replace(valor::text, '.', ''), '0'), quantos)::integer
END;

CREATE FUNCTION nigrini(mad numeric, quantos integer) RETURNS text
LANGUAGE sql IMMUTABLE STRICT PARALLEL SAFE
RETURN CASE
    WHEN quantos = 1 THEN
        CASE WHEN mad <= 0.006 THEN 'conformidade próxima'
             WHEN mad <= 0.012 THEN 'conformidade aceitável'
             WHEN mad <= 0.015 THEN 'conformidade marginal'
             ELSE 'não conformidade' END
    ELSE
        CASE WHEN mad <= 0.0012 THEN 'conformidade próxima'
             WHEN mad <= 0.0018 THEN 'conformidade aceitável'
             WHEN mad <= 0.0022 THEN 'conformidade marginal'
             ELSE 'não conformidade' END
END;

-- distribuição observada e esperada, por unidade e no total (unidade NULL)
-- quantos = 1 (primeiro dígito) ou 2 (dois primeiros)
CREATE FUNCTION benford(quantos integer, minimo integer DEFAULT 300)
RETURNS TABLE (unidade_gestora text, digitos integer, n bigint, observada numeric, esperada numeric)
LANGUAGE sql STABLE
BEGIN ATOMIC
    WITH d AS (
        SELECT unidade_gestora, primeiros_digitos(valor, quantos) AS digitos
        FROM compra
    ),
    contagem AS (
        SELECT unidade_gestora, digitos, count(*) AS c
        FROM d
        WHERE digitos IS NOT NULL
        GROUP BY GROUPING SETS ((unidade_gestora, digitos), (digitos))
    ),
    total AS (
        SELECT unidade_gestora, sum(c) AS n
        FROM contagem
        GROUP BY unidade_gestora
        HAVING sum(c) >= minimo
    ),
    grade AS (
        SELECT t.unidade_gestora, t.n, g.digitos
        FROM total t
        CROSS JOIN generate_series((10 ^ (quantos - 1))::integer, (10 ^ quantos)::integer - 1) AS g (digitos)
    )
    SELECT g.unidade_gestora, g.digitos::integer, g.n::bigint,
           coalesce(c.c, 0) / g.n,
           log(1 + 1.0 / g.digitos)
    FROM grade g
    LEFT JOIN contagem c
        ON c.unidade_gestora IS NOT DISTINCT FROM g.unidade_gestora AND c.digitos = g.digitos;
END;

-- um número por unidade: MAD e a classificação de Nigrini
CREATE FUNCTION benford_mad(quantos integer, minimo integer DEFAULT 300)
RETURNS TABLE (unidade_gestora text, n bigint, mad numeric, conformidade text)
LANGUAGE sql STABLE
BEGIN ATOMIC
    SELECT unidade_gestora, max(n), round(avg(abs(observada - esperada)), 5),
           nigrini(round(avg(abs(observada - esperada)), 5), quantos)
    FROM benford(quantos, minimo)
    GROUP BY unidade_gestora;
END;

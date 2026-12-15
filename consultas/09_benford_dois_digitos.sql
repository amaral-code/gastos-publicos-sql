-- Pergunta: quais pares de primeiros dígitos aparecem muito mais do que Benford prevê?
-- Por que importa: o teste de dois dígitos é o que Nigrini recomenda para
-- auditoria, porque mostra o valor que se repete. Um excesso em 29, 49 e
-- 99 é preço de prateleira (R$ 29,90); um excesso logo abaixo de um teto
-- é outra coisa.
-- Técnica: benford(2) no total, os dez maiores excessos em pontos
-- percentuais, e o MAD do conjunto com a classificação de Nigrini.
WITH total AS (
    SELECT mad, conformidade FROM benford_mad(2) WHERE unidade_gestora IS NULL
)
SELECT
    b.digitos,
    round(100 * b.observada, 2) AS observada_pct,
    round(100 * b.esperada, 2) AS esperada_pct,
    round(b.observada / b.esperada, 2) AS vezes_o_esperado,
    t.mad AS mad_do_conjunto,
    t.conformidade
FROM benford(2) b, total t
WHERE b.unidade_gestora IS NULL
ORDER BY b.observada - b.esperada DESC, b.digitos
LIMIT 10;

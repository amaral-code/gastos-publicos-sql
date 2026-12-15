-- Pergunta: os valores das compras seguem a Lei de Benford no primeiro dígito?
-- Por que importa: é o teste clássico de auditoria para valor inventado.
-- Antes de usar por unidade, é preciso saber se o conjunto inteiro segue
-- a lei: se nem o todo segue, o desvio de uma unidade não quer dizer nada.
-- Técnica: benford(1) (camadas/30_benford.sql): proporção observada por
-- dígito contra log10(1 + 1/d). Todas as compras abertas dos 34 meses.
SELECT
    digitos AS digito,
    n AS compras,
    round(100 * observada, 1) AS observada_pct,
    round(100 * esperada, 1) AS esperada_pct,
    round(100 * (observada - esperada), 1) AS diferenca_pp
FROM benford(1)
WHERE unidade_gestora IS NULL
ORDER BY digitos;

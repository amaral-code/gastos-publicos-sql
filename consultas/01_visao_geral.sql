-- Pergunta: quanto o governo federal gasta no cartão corporativo, e em quê?
-- Por que importa: é a régua para o resto. Sinal de R$ 1 milhão é muito
-- ou pouco dependendo do total.
-- Técnica: agregação condicional (FILTER) por ano do extrato. O ano do
-- extrato, e não o da compra, porque a sigilosa não tem data. 2026 vai
-- até outubro. Valores em R$ mil.
SELECT
    extract(year FROM t.competencia)::int AS ano,
    count(*) AS transacoes,
    round(sum(t.valor) / 1e3) AS total,
    round(100 * sum(t.valor) FILTER (WHERE tt.natureza = 'sigilo') / sum(t.valor), 1) AS sigiloso_pct,
    round(100 * sum(t.valor) FILTER (WHERE tt.natureza = 'saque') / sum(t.valor), 1) AS saque_pct,
    round(100 * sum(t.valor) FILTER (WHERE tt.natureza = 'compra') / sum(t.valor), 1) AS compra_pct,
    round(100 * sum(t.valor) FILTER (WHERE tt.natureza = 'compra' AND f.tipo = 'sem informação')
          / sum(t.valor) FILTER (WHERE tt.natureza = 'compra'), 1) AS compra_sem_fornecedor_pct,
    round(100 * sum(t.valor) FILTER (WHERE f.intermediario)
          / sum(t.valor) FILTER (WHERE tt.natureza = 'compra'), 1) AS compra_via_intermediario_pct,
    count(DISTINCT t.portador) AS portadores,
    count(DISTINCT t.unidade_gestora) AS unidades
FROM transacao t
JOIN tipo_transacao tt ON tt.id = t.tipo
JOIN favorecido f ON f.id = t.favorecido
GROUP BY 1
ORDER BY 1;

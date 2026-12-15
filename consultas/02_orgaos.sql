-- Pergunta: quais órgãos mais gastam no cartão, e quanto disso é sigiloso?
-- Por que importa: a sigilosa não passa por nenhuma regra deste
-- repositório (não tem data nem fornecedor). Saber onde ela se concentra
-- diz onde a análise é cega.
-- Técnica: agregação por órgão superior com participação no total
-- (função de janela sobre o agregado). Os 34 meses; R$ mil.
SELECT
    rtrim(left(os.nome, 45)) AS orgao_superior,
    round(sum(t.valor) / 1e3) AS total,
    round(100 * sum(t.valor) / sum(sum(t.valor)) OVER (), 1) AS do_total_pct,
    round(100 * coalesce(sum(t.valor) FILTER (WHERE tt.natureza = 'sigilo'), 0) / sum(t.valor), 1) AS sigiloso_pct,
    count(DISTINCT t.unidade_gestora) AS unidades
FROM transacao t
JOIN tipo_transacao tt ON tt.id = t.tipo
JOIN unidade_gestora u ON u.codigo = t.unidade_gestora
JOIN orgao o ON o.codigo = u.orgao
JOIN orgao_superior os ON os.codigo = o.superior
GROUP BY os.codigo, os.nome
ORDER BY total DESC, orgao_superior
LIMIT 12;

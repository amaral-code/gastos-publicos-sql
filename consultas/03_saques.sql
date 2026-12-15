-- Pergunta: quais unidades usam o cartão mais para sacar dinheiro do que para comprar?
-- Por que importa: o saque é a exceção na regra do cartão (o pagamento
-- direto deixa o fornecedor registrado; o dinheiro vivo, não). Unidade
-- que saca muito gasta sem deixar rastro de para quem pagou.
-- Técnica: participação do saque no gasto aberto (sem as sigilosas),
-- com piso de R$ 50 mil para não ranquear unidade pequena por acaso.
-- Os 34 meses; R$ mil.
WITH unidade AS (
    SELECT
        t.unidade_gestora,
        sum(t.valor) FILTER (WHERE tt.natureza = 'saque') AS saque,
        sum(t.valor) AS aberto,
        count(*) FILTER (WHERE tt.natureza = 'saque') AS saques
    FROM transacao t
    JOIN tipo_transacao tt ON tt.id = t.tipo
    WHERE tt.natureza <> 'sigilo'
    GROUP BY t.unidade_gestora
    HAVING sum(t.valor) >= 50000
)
SELECT
    x.unidade_gestora,
    rtrim(left(u.nome, 40)) AS unidade,
    rtrim(left(os.nome, 30)) AS orgao_superior,
    round(x.aberto / 1e3) AS gasto_aberto,
    round(coalesce(x.saque, 0) / 1e3) AS sacado,
    round(100 * coalesce(x.saque, 0) / x.aberto, 1) AS saque_pct,
    x.saques
FROM unidade x
JOIN unidade_gestora u ON u.codigo = x.unidade_gestora
JOIN orgao o ON o.codigo = u.orgao
JOIN orgao_superior os ON os.codigo = o.superior
ORDER BY saque_pct DESC, x.unidade_gestora
LIMIT 12;

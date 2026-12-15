-- Substitui o mês inteiro (carga.competencia, definida pelo banco.py).
-- O arquivo da CGU é o mês completo: o que sumiu do arquivo novo some do
-- fato, e o que mudou entra como está. Roda numa transação só.

DELETE FROM transacao
WHERE competencia = current_setting('carga.competencia')::date;

INSERT INTO transacao (competencia, linha, unidade_gestora, portador, favorecido, tipo, data, valor)
SELECT
    current_setting('carga.competencia')::date,
    p.linha,
    p.cod_ug,
    po.id,
    f.id,
    t.id,
    to_date(nullif(p.data_transacao, ''), 'DD/MM/YYYY'),
    replace(replace(p.valor_transacao, '.', ''), ',', '.')::numeric
FROM pouso p
LEFT JOIN portador po
    ON po.cpf_mascarado = p.cpf_portador AND po.nome = p.nome_portador
JOIN favorecido f
    ON f.chave = CASE WHEN p.doc_favorecido LIKE '***%'
                      THEN p.doc_favorecido || ' ' || p.nome_favorecido
                      ELSE p.doc_favorecido END
JOIN tipo_transacao t
    ON t.descricao = p.transacao;

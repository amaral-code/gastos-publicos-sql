-- Checagens de qualidade. Cada view devolve as linhas suspeitas; vazia
-- quer dizer limpo. O número de linhas de cada uma vai para RESPOSTAS.md,
-- e os testes plantam um erro de cada tipo para provar que a checagem acha.
--
-- As três primeiras também são conferidas pela carga antes do COMMIT; a
-- view existe para provar que o banco continua fechando depois.

-- dígitos verificadores do CNPJ (módulo 11, pesos 5..2 e 9..2 e 6..2 e 9..2)
CREATE FUNCTION cnpj_valido(cnpj text) RETURNS boolean
LANGUAGE sql IMMUTABLE STRICT PARALLEL SAFE
BEGIN ATOMIC
    WITH d AS (
        SELECT i, substr(cnpj, i, 1)::integer AS digito
        FROM generate_series(1, 14) AS i
        WHERE cnpj ~ '^\d{14}$'
    ),
    dv AS (
        SELECT
            (SELECT sum(digito * (ARRAY[5,4,3,2,9,8,7,6,5,4,3,2])[i]) FROM d WHERE i <= 12) AS s1,
            (SELECT sum(digito * (ARRAY[6,5,4,3,2,9,8,7,6,5,4,3,2])[i]) FROM d WHERE i <= 13) AS s2
    )
    SELECT cnpj ~ '^\d{14}$'
       AND cnpj !~ '^(\d)\1{13}$'
       AND substr(cnpj, 13, 1)::integer = CASE WHEN s1 % 11 < 2 THEN 0 ELSE 11 - s1 % 11 END
       AND substr(cnpj, 14, 1)::integer = CASE WHEN s2 % 11 < 2 THEN 0 ELSE 11 - s2 % 11 END
    FROM dv;
END;

-- q01: o mês no fato não tem as linhas que o arquivo tinha
CREATE VIEW q01_linhas_diferentes_do_arquivo AS
SELECT a.nome, a.linhas AS no_arquivo, count(t.linha) AS no_fato
FROM arquivo a
LEFT JOIN transacao t USING (competencia)
GROUP BY a.nome, a.linhas
HAVING count(t.linha) <> a.linhas;

-- q02: a soma do mês no fato não é a soma do arquivo
CREATE VIEW q02_soma_diferente_do_arquivo AS
SELECT a.nome, a.valor AS no_arquivo, coalesce(sum(t.valor), 0) AS no_fato
FROM arquivo a
LEFT JOIN transacao t USING (competencia)
GROUP BY a.nome, a.valor
HAVING coalesce(sum(t.valor), 0) <> a.valor;

-- q03: valor zero ou negativo (estorno viria assim; até hoje não veio)
CREATE VIEW q03_valor_nao_positivo AS
SELECT * FROM transacao WHERE valor <= 0;

-- q04: transação com data depois do mês do extrato em que ela saiu
CREATE VIEW q04_data_depois_do_extrato AS
SELECT * FROM transacao
WHERE data >= competencia + interval '1 month';

-- q05: transação lançada mais de 60 dias antes do extrato. A fatura
-- fecha em torno do dia 20; até dois meses é o normal.
CREATE VIEW q05_lancamento_atrasado AS
SELECT * FROM transacao
WHERE data < competencia - interval '60 days';

-- q06: sigilosa com algum dado que a CGU diz não publicar
CREATE VIEW q06_sigilosa_com_dado_aberto AS
SELECT t.*
FROM transacao t
JOIN tipo_transacao tt ON tt.id = t.tipo
WHERE tt.natureza = 'sigilo'
  AND (t.portador IS NOT NULL OR t.data IS NOT NULL);

-- q07: transação aberta (não sigilosa) sem data ou sem portador
CREATE VIEW q07_aberta_sem_data_ou_portador AS
SELECT t.*
FROM transacao t
JOIN tipo_transacao tt ON tt.id = t.tipo
WHERE tt.natureza <> 'sigilo'
  AND (t.data IS NULL OR t.portador IS NULL);

-- q08: compra cujo fornecedor a CGU não identificou (documento -1).
-- É quanto dinheiro saiu do cartão sem dizer para quem.
CREATE VIEW q08_compra_sem_fornecedor AS
SELECT t.*
FROM transacao t
JOIN tipo_transacao tt ON tt.id = t.tipo AND tt.natureza = 'compra'
JOIN favorecido f ON f.id = t.favorecido
WHERE f.tipo = 'sem informação';

-- q09: favorecido com CNPJ de dígito verificador inválido
CREATE VIEW q09_cnpj_invalido AS
SELECT f.*, count(t.linha) AS transacoes
FROM favorecido f
JOIN transacao t ON t.favorecido = f.id
WHERE f.tipo = 'empresa'
  AND NOT cnpj_valido(f.documento)
GROUP BY f.id;

-- q10: linhas idênticas no mesmo mês (unidade, portador, fornecedor,
-- tipo, data e valor iguais). Não é erro por si: dois almoços de R$ 35,00
-- no mesmo restaurante e no mesmo dia são duas linhas. Fica como medida.
CREATE VIEW q10_linhas_identicas AS
SELECT competencia, unidade_gestora, portador, favorecido, tipo, data, valor, count(*) AS vezes
FROM transacao
WHERE data IS NOT NULL
GROUP BY competencia, unidade_gestora, portador, favorecido, tipo, data, valor
HAVING count(*) > 1;

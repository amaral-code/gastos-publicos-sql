-- Sinais de risco. Sinal não é irregularidade: é onde um auditor olharia
-- primeiro. Compra acima do limite pode ter autorização; compra no sábado
-- pode ser operação de campo. Cada regra diz o que ela vê, e o README diz
-- o que ela não vê.
--
-- valor em reais com vírgula, para o detalhe que vai para as respostas
CREATE FUNCTION reais(valor numeric) RETURNS text
LANGUAGE sql IMMUTABLE STRICT PARALLEL SAFE
RETURN replace(round(valor, 2)::text, '.', ',');

-- Todas devolvem as mesmas colunas, para caber num UNION ALL (sinal):
-- regra, unidade_gestora, favorecido, portador, data, transacoes, valor, detalhe

-- R1. Compra acima do limite de pequeno vulto.
-- O limite é por despesa, e uma compra pode ter mais de um item: o
-- extrato não mostra itens, então a regra vê a transação inteira.
CREATE VIEW sinal_acima_do_limite AS
SELECT
    'acima do limite'::text AS regra,
    unidade_gestora, favorecido, portador, data,
    1 AS transacoes,
    valor,
    format('R$ %s, limite R$ %s', reais(valor), reais(limite)) AS detalhe
FROM compra
WHERE valor > limite;

-- R2. Fracionamento: a mesma unidade paga o mesmo fornecedor no mesmo dia
-- em duas ou mais compras, cada uma dentro do limite e a soma acima dele.
-- É o desenho de quem divide uma despesa para não passar do teto.
-- Mesmo dia é a janela mais estreita (e a mais defensável); dividir em
-- dias seguidos escapa desta regra e é assunto da consulta 06.
-- Intermediário de pagamento fica fora: dois pagamentos ao Pagar.me no
-- mesmo dia podem ser duas lojas diferentes.
CREATE VIEW sinal_fracionamento AS
SELECT
    'fracionamento'::text AS regra,
    unidade_gestora, favorecido, NULL::integer AS portador, data,
    count(*)::integer AS transacoes,
    sum(valor) AS valor,
    format('%s compras somando R$ %s, limite R$ %s', count(*), reais(sum(valor)), reais(max(limite))) AS detalhe
FROM compra c
JOIN favorecido f ON f.id = c.favorecido
WHERE c.tipo_favorecido = 'empresa' AND NOT f.intermediario AND c.limite IS NOT NULL
GROUP BY unidade_gestora, favorecido, data
HAVING count(*) >= 2 AND max(valor) <= max(limite) AND sum(valor) > max(limite);

-- R3. Valor atípico para o fornecedor: muito longe do que ele costuma
-- receber do governo. Desvio robusto (mediana e MAD, não média e desvio
-- padrão): a média é puxada pelo próprio valor que se quer achar.
-- z robusto = (valor - mediana) / (1,4826 * MAD); 1,4826 faz o MAD valer
-- um desvio padrão quando a distribuição é normal.
-- Só fornecedor com 20 ou mais compras (com menos, a mediana não diz
-- nada), MAD maior que zero e valor acima de R$ 1.000. Intermediário de
-- pagamento fica fora: a "mediana do Pagar.me" mistura milhares de lojas.
CREATE VIEW sinal_valor_atipico AS
WITH mediana AS (
    SELECT c.favorecido, count(*) AS n, percentile_cont(0.5) WITHIN GROUP (ORDER BY c.valor) AS med
    FROM compra c
    JOIN favorecido f ON f.id = c.favorecido
    WHERE c.tipo_favorecido = 'empresa' AND NOT f.intermediario
    GROUP BY c.favorecido
    HAVING count(*) >= 20
),
mad AS (
    SELECT c.favorecido, m.n, m.med,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY abs(c.valor - m.med)) AS mad
    FROM compra c
    JOIN mediana m USING (favorecido)
    GROUP BY c.favorecido, m.n, m.med
)
SELECT
    'valor atípico'::text AS regra,
    c.unidade_gestora, c.favorecido, c.portador, c.data,
    1 AS transacoes,
    c.valor,
    format('mediana do fornecedor R$ %s em %s compras; z robusto %s',
           reais(round(m.med::numeric, 2)), m.n,
           replace(round(((c.valor - m.med) / (1.4826 * m.mad))::numeric, 1)::text, '.', ',')) AS detalhe
FROM compra c
JOIN mad m USING (favorecido)
WHERE m.mad > 0
  AND c.valor > 1000
  AND (c.valor - m.med) / (1.4826 * m.mad) > 6;

-- R4. Compra em fim de semana. Fraco sozinho (polícia, fiscalização e
-- saúde trabalham no sábado), útil somado aos outros. Feriado não entra:
-- exigiria um calendário por município.
CREATE VIEW sinal_fim_de_semana AS
SELECT
    'fim de semana'::text AS regra,
    unidade_gestora, favorecido, portador, data,
    1 AS transacoes,
    valor,
    CASE extract(isodow FROM data) WHEN 6 THEN 'sábado' ELSE 'domingo' END AS detalhe
FROM compra
WHERE extract(isodow FROM data) >= 6;

CREATE VIEW sinal AS
SELECT * FROM sinal_acima_do_limite
UNION ALL SELECT * FROM sinal_fracionamento
UNION ALL SELECT * FROM sinal_valor_atipico
UNION ALL SELECT * FROM sinal_fim_de_semana;

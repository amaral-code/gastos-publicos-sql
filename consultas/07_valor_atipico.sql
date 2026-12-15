-- Pergunta: quais compras ficam mais longe do que o fornecedor costuma cobrar?
-- Por que importa: um fornecedor que recebe R$ 150 por compra e de repente
-- recebe R$ 4.000 merece uma pergunta. Erro de digitação, compra fora do
-- ramo ou preço fora de mercado aparecem aqui.
-- Técnica: a regra R3 (z robusto pela mediana e pelo MAD). Mostra o
-- fornecedor (empresa, CNPJ é público) e a unidade; o portador não.
SELECT
    s.unidade_gestora,
    rtrim(left(f.nome, 35)) AS fornecedor,
    s.data,
    s.valor,
    s.detalhe
FROM sinal_valor_atipico s
JOIN favorecido f ON f.id = s.favorecido
ORDER BY s.valor DESC, s.data, s.unidade_gestora
LIMIT 12;

-- Pouso: o CSV da CGU como ele vem, tudo texto. Um mês por vez.
-- A linha do arquivo é a identidade da transação: a fonte não tem id, e
-- 2,7% das linhas são idênticas a outra do mesmo mês (dois cafés de
-- R$ 6,00 no mesmo dia são duas compras, não uma duplicata).
CREATE UNLOGGED TABLE pouso (
    linha             integer GENERATED ALWAYS AS IDENTITY,
    cod_orgao_sup     text,
    nome_orgao_sup    text,
    cod_orgao         text,
    nome_orgao        text,
    cod_ug            text,
    nome_ug           text,
    ano_extrato       text,
    mes_extrato       text,
    cpf_portador      text,
    nome_portador     text,
    doc_favorecido    text,
    nome_favorecido   text,
    transacao         text,
    data_transacao    text,
    valor_transacao   text
);

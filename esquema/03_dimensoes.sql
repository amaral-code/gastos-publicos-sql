-- Dimensões. Códigos de órgão e unidade são texto: são identificadores,
-- não quantidades, e conta com eles não faz sentido.

CREATE TABLE orgao_superior (
    codigo text PRIMARY KEY,
    nome   text NOT NULL
);

CREATE TABLE orgao (
    codigo   text PRIMARY KEY,
    nome     text NOT NULL,
    superior text NOT NULL REFERENCES orgao_superior
);

CREATE TABLE unidade_gestora (
    codigo text PRIMARY KEY,
    nome   text NOT NULL,
    orgao  text NOT NULL REFERENCES orgao
);

-- O CPF vem mascarado (***.562.861-**) e se repete entre pessoas
-- diferentes: 71 máscaras têm mais de um nome. A chave é o par.
-- O nome fica só aqui. Nenhuma consulta do repositório o seleciona: um
-- sinal de risco não é acusação, e o portador aparece pelo id.
CREATE TABLE portador (
    id            integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    cpf_mascarado text NOT NULL,
    nome          text NOT NULL,
    UNIQUE (cpf_mascarado, nome)
);

-- Favorecido: CNPJ (empresa), CPF mascarado (pessoa física) ou um dos
-- códigos especiais da CGU (-11 sigiloso, -2 saque, -1 sem informação).
-- O CPF mascarado se repete entre pessoas, então entra com o nome na chave.
CREATE TABLE favorecido (
    id        integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    chave     text NOT NULL UNIQUE,
    documento text NOT NULL,
    nome      text NOT NULL,
    tipo      text NOT NULL GENERATED ALWAYS AS (
        CASE
            WHEN documento ~ '^\d{14}$' THEN 'empresa'
            WHEN documento LIKE '***%' THEN 'pessoa física'
            WHEN documento = '-11' THEN 'sigiloso'
            WHEN documento = '-2' THEN 'não se aplica'
            ELSE 'sem informação'
        END
    ) STORED,
    -- Intermediário de pagamento (subcredenciador, "maquininha", carteira
    -- digital): o extrato mostra quem recebeu, e quando a loja usa um
    -- desses, quem recebeu foi o intermediário. A loja de verdade não
    -- aparece. Marcado pelo nome, com padrões conferidos à mão contra a
    -- lista de favorecidos (o Banco Central tem o cadastro oficial, mas
    -- sem CNPJ num arquivo simples de baixar).
    intermediario boolean NOT NULL GENERATED ALWAYS AS (
        documento ~ '^\d{14}$' AND nome ~ (
            '\mPAGAMENTOS?\M|INTERMEDIADORA|RECEBIVEIS'
            '|^PAGAR\.ME|^PAGSEGURO|^STONE (PAGAMENTOS|INSTITUICAO)|^CIELO|^GETNET|^ADYEN|^SUMUP|^SAFE2PAY|^AMERICA PAYMENT'
        )
    ) STORED
);

-- Tipo de transação do extrato. A natureza é o que as regras usam.
CREATE TABLE tipo_transacao (
    id            smallint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    descricao     text NOT NULL UNIQUE,
    natureza      text NOT NULL GENERATED ALWAYS AS (
        CASE
            WHEN descricao LIKE 'Informa%sigilo' THEN 'sigilo'
            WHEN descricao LIKE 'SAQUE%' THEN 'saque'
            WHEN descricao LIKE 'COMP%' THEN 'compra'
            ELSE 'outro'
        END
    ) STORED,
    internacional boolean NOT NULL GENERATED ALWAYS AS (descricao LIKE '%INT$%') STORED
);

-- Limite de cada despesa de pequeno vulto paga por suprimento de fundos:
-- 5% do valor do art. 75, II da Lei 14.133/2021 (Portaria Normativa MF
-- 1.344/2023, em vigor desde 1/12/2023, que revogou a Portaria MF
-- 95/2002). O valor do art. 75 muda todo ano por decreto. 5% de 65.492,11
-- dá 3.274,60 truncado, o mesmo número do guia do Ministério para 2026.
--
-- Compra com data anterior a 1/12/2023 (1.937 linhas, extratos do começo
-- de 2024) caía na regra antiga e fica fora das regras de limite: não há
-- linha da tabela para ela.
CREATE TABLE limite_pequeno_vulto (
    vigente_de  date PRIMARY KEY,
    vigente_ate date NOT NULL,
    art75_ii    numeric(12, 2) NOT NULL,
    decreto     text NOT NULL,
    limite      numeric(10, 2) NOT NULL GENERATED ALWAYS AS (trunc(art75_ii * 0.05, 2)) STORED,
    CHECK (vigente_ate >= vigente_de)
);

INSERT INTO limite_pequeno_vulto (vigente_de, vigente_ate, art75_ii, decreto) VALUES
    ('2023-12-01', '2023-12-31', 57208.33, 'Decreto 11.317/2022'),
    ('2024-01-01', '2024-12-31', 59906.02, 'Decreto 11.871/2023'),
    ('2025-01-01', '2025-12-31', 62725.59, 'Decreto 12.343/2024'),
    ('2026-01-01', '2026-12-31', 65492.11, 'Decreto 12.807/2025');


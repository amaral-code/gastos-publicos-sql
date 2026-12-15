-- Controle da carga: um arquivo por mês do extrato.
--
-- A CGU pode republicar o arquivo de um mês (lançamento que chega
-- atrasado). Por isso o mês é a unidade de carga: arquivo com outro
-- SHA-256 substitui o mês inteiro, e o histórico disso fica em carga_log.

CREATE TABLE arquivo (
    nome         text PRIMARY KEY,               -- 202510_CPGF.zip
    competencia  date NOT NULL UNIQUE,           -- mês do extrato (dia 1)
    sha256       text NOT NULL,
    linhas       integer NOT NULL,
    valor        numeric(14, 2) NOT NULL,        -- soma do arquivo, conferida contra o fato
    carregado_em timestamptz NOT NULL DEFAULT clock_timestamp()
);

CREATE TABLE carga_log (
    nome           text NOT NULL,
    sha256         text NOT NULL,
    acao           text NOT NULL CHECK (acao IN ('nova', 'substituida', 'igual')),
    linhas_antes   integer NOT NULL,
    linhas_depois  integer NOT NULL,
    carregado_em   timestamptz NOT NULL DEFAULT clock_timestamp()
);

-- de onde vieram os dados deste esquema (o responder.py escreve no cabeçalho)
CREATE TABLE fonte (pasta text NOT NULL CHECK (pasta IN ('completo', 'amostra')));
CREATE UNIQUE INDEX fonte_unica ON fonte ((true));

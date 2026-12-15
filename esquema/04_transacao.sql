-- Fato: uma linha por transação do extrato.
-- Nas sigilosas (Presidência, Justiça, Fazenda e Defesa) a CGU não
-- publica portador, favorecido nem data: só a unidade e o valor. Elas
-- ficam no fato (são 49% do valor) e as regras que dependem de data ou
-- de fornecedor simplesmente não as alcançam. Isso é dito no README.
CREATE TABLE transacao (
    competencia     date NOT NULL REFERENCES arquivo (competencia),
    linha           integer NOT NULL,
    unidade_gestora text NOT NULL REFERENCES unidade_gestora,
    portador        integer REFERENCES portador,
    favorecido      integer NOT NULL REFERENCES favorecido,
    tipo            smallint NOT NULL REFERENCES tipo_transacao,
    data            date,
    valor           numeric(12, 2) NOT NULL,
    PRIMARY KEY (competencia, linha)
);

-- as regras agrupam por unidade, fornecedor e dia
CREATE INDEX transacao_ug_fav_data ON transacao (unidade_gestora, favorecido, data);
CREATE INDEX transacao_portador ON transacao (portador);

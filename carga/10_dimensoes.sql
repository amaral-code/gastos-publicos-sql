-- Dimensões a partir do pouso. Nome que muda (unidade renomeada,
-- fornecedor que troca de razão social) fica com o do mês mais recente
-- carregado: a carga anda em ordem de mês.

INSERT INTO orgao_superior (codigo, nome)
SELECT DISTINCT ON (cod_orgao_sup) cod_orgao_sup, nome_orgao_sup
FROM pouso
ORDER BY cod_orgao_sup, linha DESC
ON CONFLICT (codigo) DO UPDATE SET nome = excluded.nome;

INSERT INTO orgao (codigo, nome, superior)
SELECT DISTINCT ON (cod_orgao) cod_orgao, nome_orgao, cod_orgao_sup
FROM pouso
ORDER BY cod_orgao, linha DESC
ON CONFLICT (codigo) DO UPDATE SET nome = excluded.nome, superior = excluded.superior;

INSERT INTO unidade_gestora (codigo, nome, orgao)
SELECT DISTINCT ON (cod_ug) cod_ug, nome_ug, cod_orgao
FROM pouso
ORDER BY cod_ug, linha DESC
ON CONFLICT (codigo) DO UPDATE SET nome = excluded.nome, orgao = excluded.orgao;

INSERT INTO portador (cpf_mascarado, nome)
SELECT DISTINCT cpf_portador, nome_portador
FROM pouso
WHERE cpf_portador <> ''
ON CONFLICT DO NOTHING;

INSERT INTO favorecido (chave, documento, nome)
SELECT DISTINCT ON (chave) chave, doc_favorecido, nome_favorecido
FROM (
    SELECT
        CASE WHEN doc_favorecido LIKE '***%' THEN doc_favorecido || ' ' || nome_favorecido ELSE doc_favorecido END AS chave,
        doc_favorecido, nome_favorecido, linha
    FROM pouso
) p
ORDER BY chave, linha DESC
ON CONFLICT (chave) DO UPDATE SET nome = excluded.nome;

INSERT INTO tipo_transacao (descricao)
SELECT DISTINCT transacao FROM pouso
ON CONFLICT DO NOTHING;

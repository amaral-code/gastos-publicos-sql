-- Rede de fornecedores: unidades e fornecedores ligados por sinais de
-- limite (acima do limite ou fracionamento). Se a unidade A fracionou com
-- o fornecedor X, e X também aparece fracionado na unidade B, as três
-- ficam no mesmo componente. Um componente grande diz que o problema é do
-- fornecedor (ou de um jeito de comprar), não de uma unidade só.
--
-- Componente conexo por CTE recursiva: cada nó parte de si mesmo e anda
-- pelas arestas; o componente é o menor nó que ele alcança. O UNION (sem
-- ALL) descarta o par (raiz, nó) já visto, e é isso que faz a recursão
-- terminar num grafo com ciclos.
--
-- Custo: cada nó visita o componente inteiro, então é quadrático no
-- tamanho do maior componente. Com as arestas só dos sinais de limite
-- (milhares de nós, componentes pequenos) roda em segundos; com todas as
-- compras (um componente gigante) não rodaria.

-- Nó de fornecedor é a raiz do CNPJ (os 8 primeiros dígitos): a mesma
-- empresa com filiais em cidades diferentes é um nó só.
-- Só empresa que não é intermediário de pagamento: o Pagar.me tem compra
-- acima do limite em 59 unidades, e com ele tudo virava um componente só,
-- ligado por uma maquininha e não por um fornecedor.
CREATE VIEW aresta AS
SELECT DISTINCT
    'ug:' || s.unidade_gestora AS de,
    'cnpj:' || left(f.documento, 8) AS para
FROM sinal s
JOIN favorecido f ON f.id = s.favorecido
WHERE s.regra IN ('acima do limite', 'fracionamento')
  AND f.tipo = 'empresa'
  AND NOT f.intermediario;

-- max_unidades: tira da rede o fornecedor ligado a mais unidades do que
-- isso. Sem ele (NULL), redes nacionais (home centers, papelaria,
-- locadora de carro) ligam unidades que não têm nada em comum além de
-- comprar no mesmo lugar, e sobra um componente gigante.
CREATE FUNCTION componentes(max_unidades integer DEFAULT NULL)
RETURNS TABLE (no text, componente text)
LANGUAGE sql STABLE
BEGIN ATOMIC
    WITH RECURSIVE
    grau AS (
        SELECT para, count(*) AS unidades FROM aresta GROUP BY para
    ),
    usada AS (
        SELECT a.de, a.para
        FROM aresta a
        JOIN grau g USING (para)
        WHERE max_unidades IS NULL OR g.unidades <= max_unidades
    ),
    ligacao (a, b) AS (
        SELECT de, para FROM usada
        UNION
        SELECT para, de FROM usada
    ),
    alcance (raiz, no) AS (
        SELECT DISTINCT a, a FROM ligacao
        UNION
        SELECT al.raiz, l.b
        FROM alcance al
        JOIN ligacao l ON l.a = al.no
    )
    SELECT no, min(raiz)
    FROM alcance
    GROUP BY no;
END;

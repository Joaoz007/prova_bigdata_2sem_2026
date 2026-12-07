-- Modelo dimensional da MercadoFacil
-- Dialeto: PostgreSQL
--
-- Grão da fato: um registro por evento de compra.
-- Somente eventos com event_type = 'purchase' devem ser carregados.

CREATE SCHEMA IF NOT EXISTS dw;

-- =========================================================
-- DIMENSÃO PRODUTO
-- =========================================================

CREATE TABLE IF NOT EXISTS dw.dim_produto (
    produto_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    product_id BIGINT NOT NULL UNIQUE,
    titulo VARCHAR(255) NOT NULL,
    marca VARCHAR(150) NOT NULL,
    categoria VARCHAR(150) NOT NULL
);

-- =========================================================
-- DIMENSÃO USUÁRIO
-- =========================================================

CREATE TABLE IF NOT EXISTS dw.dim_usuario (
    usuario_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id BIGINT NOT NULL UNIQUE
);

-- =========================================================
-- DIMENSÃO TEMPO
-- =========================================================

CREATE TABLE IF NOT EXISTS dw.dim_tempo (
    tempo_key BIGINT PRIMARY KEY,
    data DATE NOT NULL,
    ano INTEGER NOT NULL,
    mes INTEGER NOT NULL,
    dia INTEGER NOT NULL,
    hora INTEGER NOT NULL,

    CONSTRAINT uq_dim_tempo_data_hora
        UNIQUE (data, hora),

    CONSTRAINT ck_dim_tempo_mes
        CHECK (mes BETWEEN 1 AND 12),

    CONSTRAINT ck_dim_tempo_dia
        CHECK (dia BETWEEN 1 AND 31),

    CONSTRAINT ck_dim_tempo_hora
        CHECK (hora BETWEEN 0 AND 23)
);

-- =========================================================
-- TABELA FATO DE VENDAS
-- =========================================================

CREATE TABLE IF NOT EXISTS dw.fato_vendas (
    venda_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    event_id VARCHAR(100) NOT NULL UNIQUE,
    produto_key BIGINT NOT NULL,
    usuario_key BIGINT NOT NULL,
    tempo_key INTEGER NOT NULL,
    receita NUMERIC(12, 2) NOT NULL,
    quantidade INTEGER NOT NULL DEFAULT 1,

    CONSTRAINT fk_venda_produto
        FOREIGN KEY (produto_key)
        REFERENCES dw.dim_produto (produto_key),

    CONSTRAINT fk_venda_usuario
        FOREIGN KEY (usuario_key)
        REFERENCES dw.dim_usuario (usuario_key),

    CONSTRAINT fk_venda_tempo
        FOREIGN KEY (tempo_key)
        REFERENCES dw.dim_tempo (tempo_key),

    CONSTRAINT ck_venda_receita
        CHECK (receita >= 0),

    CONSTRAINT ck_venda_quantidade
        CHECK (quantidade > 0)
);

-- Índices para apoiar consultas analíticas.
CREATE INDEX IF NOT EXISTS idx_fato_vendas_produto
    ON dw.fato_vendas (produto_key);

CREATE INDEX IF NOT EXISTS idx_fato_vendas_usuario
    ON dw.fato_vendas (usuario_key);

CREATE INDEX IF NOT EXISTS idx_fato_vendas_tempo
    ON dw.fato_vendas (tempo_key);

-- =========================================================
-- CONSULTA ANALÍTICA: RECEITA POR CATEGORIA
-- =========================================================

SELECT
    p.categoria,
    CAST(SUM(f.receita) AS NUMERIC(12, 2)) AS revenue
FROM dw.fato_vendas AS f
INNER JOIN dw.dim_produto AS p
    ON p.produto_key = f.produto_key
GROUP BY
    p.categoria
ORDER BY
    revenue DESC,
    p.categoria ASC;

-- =========================================================
-- CONSULTA ANALÍTICA: TOP 5 CATEGORIAS
-- =========================================================

SELECT
    categoria,
    revenue,
    ROW_NUMBER() OVER (
        ORDER BY revenue DESC, categoria ASC
    ) AS rank
FROM (
    SELECT
        p.categoria,
        CAST(SUM(f.receita) AS NUMERIC(12, 2)) AS revenue
    FROM dw.fato_vendas AS f
    INNER JOIN dw.dim_produto AS p
        ON p.produto_key = f.produto_key
    GROUP BY
        p.categoria
) AS receitas
ORDER BY
    revenue DESC,
    categoria ASC
LIMIT 5;

from app.db import mysql_conn, pg_conn


def crear_esquema():
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id BIGINT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                category VARCHAR(50) NOT NULL,
                price NUMERIC(10,2) NOT NULL,
                stock INT NOT NULL,
                seller VARCHAR(80) NOT NULL
            )""")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_products_category ON products (category)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_products_price ON products (price)")
        cur.execute("CREATE SEQUENCE IF NOT EXISTS products_id_seq START 1000000")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS sync_pendientes (
                id BIGSERIAL PRIMARY KEY,
                producto_id BIGINT NOT NULL,
                tienda VARCHAR(10) NOT NULL,
                accion VARCHAR(10) NOT NULL DEFAULT 'borrar',
                error TEXT,
                intentos INT NOT NULL DEFAULT 0,
                creado_en TIMESTAMPTZ NOT NULL DEFAULT now(),
                UNIQUE (producto_id, tienda)
            )""")
        conn.commit()
    with mysql_conn() as conn:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id BIGINT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                category VARCHAR(50) NOT NULL,
                price DECIMAL(10,2) NOT NULL,
                stock INT NOT NULL,
                seller VARCHAR(80) NOT NULL,
                INDEX idx_category (category),
                INDEX idx_price (price)
            )""")
        conn.commit()

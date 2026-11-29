"""Crea la tabla de publicaciones en PostgreSQL (ejecutar una vez)."""
from app.db import get_pg

conn = get_pg()
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS publicaciones (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    tipo VARCHAR(12) NOT NULL CHECK (tipo IN ('articulo', 'vehiculo', 'propiedad')),
    titulo VARCHAR(100) NOT NULL,
    precio BIGINT NOT NULL CHECK (precio >= 0),
    categoria VARCHAR(50),
    estado VARCHAR(30),
    descripcion VARCHAR(1000),
    ciudad VARCHAR(60) NOT NULL,
    codigo_postal CHAR(5) NOT NULL,
    detalles JSONB NOT NULL DEFAULT '{}'::jsonb,
    activa BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en TIMESTAMPTZ NOT NULL DEFAULT now()
)
""")
cur.execute(
    "CREATE INDEX IF NOT EXISTS idx_pub_user ON publicaciones (user_id, creado_en DESC)"
)
conn.commit()
conn.close()
print("Tabla publicaciones lista")

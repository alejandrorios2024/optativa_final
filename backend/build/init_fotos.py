"""Crea la tabla de fotos en PostgreSQL (ejecutar una vez)."""
from app.db import get_pg

conn = get_pg()
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS fotos (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    publicacion_id BIGINT REFERENCES publicaciones(id) ON DELETE CASCADE,
    nombre VARCHAR(32) NOT NULL UNIQUE,
    orden SMALLINT NOT NULL DEFAULT 0,
    creado_en TIMESTAMPTZ NOT NULL DEFAULT now()
)
""")
cur.execute("CREATE INDEX IF NOT EXISTS idx_fotos_pub ON fotos (publicacion_id, orden)")
conn.commit()
conn.close()
print("Tabla fotos lista")

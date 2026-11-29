"""Crea la tabla de usuarios en PostgreSQL (ejecutar una vez)."""
from app.db import get_pg

conn = get_pg()
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    id BIGSERIAL PRIMARY KEY,
    nombre VARCHAR(80) NOT NULL,
    identificador VARCHAR(254) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    intentos_fallidos INT NOT NULL DEFAULT 0,
    bloqueado_hasta TIMESTAMPTZ,
    creado_en TIMESTAMPTZ NOT NULL DEFAULT now()
)
""")
conn.commit()
conn.close()
print("Tabla users lista")

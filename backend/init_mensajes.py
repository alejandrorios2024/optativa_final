"""Crea las tablas de conversaciones y mensajes (ejecutar una vez)."""
from app.db import get_pg

conn = get_pg()
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS conversaciones (
    id BIGSERIAL PRIMARY KEY,
    publicacion_id BIGINT NOT NULL REFERENCES publicaciones(id) ON DELETE CASCADE,
    comprador_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    vendedor_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    creado_en TIMESTAMPTZ NOT NULL DEFAULT now(),
    actualizado_en TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (publicacion_id, comprador_id),
    CHECK (comprador_id <> vendedor_id)
)
""")
cur.execute("""
CREATE TABLE IF NOT EXISTS mensajes (
    id BIGSERIAL PRIMARY KEY,
    conversacion_id BIGINT NOT NULL REFERENCES conversaciones(id) ON DELETE CASCADE,
    remitente_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    texto VARCHAR(1000) NOT NULL,
    leido BOOLEAN NOT NULL DEFAULT FALSE,
    creado_en TIMESTAMPTZ NOT NULL DEFAULT now()
)
""")
cur.execute("CREATE INDEX IF NOT EXISTS idx_msg_conv ON mensajes (conversacion_id, id)")
cur.execute("CREATE INDEX IF NOT EXISTS idx_conv_comprador ON conversaciones (comprador_id)")
cur.execute("CREATE INDEX IF NOT EXISTS idx_conv_vendedor ON conversaciones (vendedor_id)")
conn.commit()
conn.close()
print("Tablas conversaciones y mensajes listas")

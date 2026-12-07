"""Crea una publicación (solo PostgreSQL) por cada fila de products. Idempotente."""
from psycopg2.extras import Json

from app.db import pg_conn

CIUDADES = [("Jiutepec", "62550"), ("Cuernavaca", "62000"), ("Temixco", "62580"),
            ("Cuautla", "62740"), ("Xochitepec", "62790"), ("Yautepec", "62730")]
ESTADOS = ("Nuevo", "Seminuevo", "Usado", "Como nuevo", "Open box")


def _estado(nombre):
    cola = nombre.rsplit(" - ", 1)[-1]
    return cola if cola in ESTADOS else "Usado"


def publicar_productos(user_id=None, desde=0, hasta=10**12, limite=5000, dry_run=True):
    limite = max(1, min(int(limite), 20000))
    with pg_conn() as conn:
        cur = conn.cursor()
        if user_id is None:
            cur.execute("SELECT id FROM users ORDER BY id LIMIT 1")
            fila = cur.fetchone()
            if not fila:
                return {"error": "No hay usuarios en PostgreSQL de AWS. Registra uno primero."}
            user_id = fila["id"]
        cur.execute(
            "SELECT p.id, p.name, p.category, p.price, p.seller FROM products p "
            "WHERE p.id BETWEEN %s AND %s AND NOT EXISTS ("
            "SELECT 1 FROM publicaciones b WHERE b.detalles->>'producto_id' = p.id::text) "
            "ORDER BY p.id LIMIT %s", (desde, hasta, limite))
        filas = cur.fetchall()
        informe = {"user_id": user_id, "por_publicar": len(filas),
                   "ejemplo": [dict(f, price=str(f["price"])) for f in filas[:3]]}
        if dry_run:
            informe["dry_run"] = True
            return informe
        for f in filas:
            ciudad, cp = CIUDADES[f["id"] % len(CIUDADES)]
            cur.execute(
                "INSERT INTO publicaciones (user_id, tipo, titulo, precio, categoria, estado,"
                " descripcion, ciudad, codigo_postal, detalles) "
                "VALUES (%s,'articulo',%s,%s,%s,%s,%s,%s,%s,%s)",
                (user_id, f["name"], int(f["price"]), f["category"], _estado(f["name"]),
                 f"{f['name']}. Publicado por {f['seller']}.", ciudad, cp,
                 Json({"producto_id": str(f["id"])})))
        conn.commit()
        informe["publicadas"] = len(filas)
        return informe

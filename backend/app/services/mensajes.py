from app.db import pg_conn

MAX_POR_MINUTO = 20

_FOTO = (
    "(SELECT fo.nombre FROM fotos fo WHERE fo.publicacion_id = p.id "
    " ORDER BY fo.orden LIMIT 1)"
)


class SinAcceso(Exception):
    pass


class PublicacionNoDisponible(Exception):
    pass


class AutoMensaje(Exception):
    pass


class Limite(Exception):
    pass


def _revisar_limite(cur, user_id: int) -> None:
    cur.execute(
        "SELECT count(*) AS n FROM mensajes "
        "WHERE remitente_id = %s AND creado_en > now() - interval '60 seconds'",
        (user_id,),
    )
    if cur.fetchone()["n"] >= MAX_POR_MINUTO:
        raise Limite()


def iniciar(user_id: int, pub_id: int, texto: str) -> int:
    """Abre (o reutiliza) la conversación del comprador con el dueño y envía el mensaje."""
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT user_id FROM publicaciones WHERE id = %s AND activa", (pub_id,))
        pub = cur.fetchone()
        if not pub:
            raise PublicacionNoDisponible()
        if pub["user_id"] == user_id:
            raise AutoMensaje()
        _revisar_limite(cur, user_id)
        cur.execute(
            "INSERT INTO conversaciones (publicacion_id, comprador_id, vendedor_id) "
            "VALUES (%s, %s, %s) "
            "ON CONFLICT (publicacion_id, comprador_id) "
            "DO UPDATE SET actualizado_en = now() RETURNING id",
            (pub_id, user_id, pub["user_id"]),
        )
        cid = cur.fetchone()["id"]
        cur.execute(
            "INSERT INTO mensajes (conversacion_id, remitente_id, texto) "
            "VALUES (%s, %s, %s)",
            (cid, user_id, texto),
        )
        conn.commit()
    return cid


def enviar(user_id: int, cid: int, texto: str) -> None:
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT id FROM conversaciones "
            "WHERE id = %s AND (comprador_id = %s OR vendedor_id = %s)",
            (cid, user_id, user_id),
        )
        if not cur.fetchone():
            raise SinAcceso()
        _revisar_limite(cur, user_id)
        cur.execute(
            "INSERT INTO mensajes (conversacion_id, remitente_id, texto) "
            "VALUES (%s, %s, %s)",
            (cid, user_id, texto),
        )
        cur.execute(
            "UPDATE conversaciones SET actualizado_en = now() WHERE id = %s", (cid,)
        )
        conn.commit()


def obtener(user_id: int, cid: int):
    """Devuelve (conversación, mensajes) y marca como leídos los del otro usuario."""
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT c.id, c.publicacion_id, p.titulo, p.precio, "
            "p.activa AS publicacion_activa, (c.comprador_id = %s) AS soy_comprador, "
            "u.nombre AS otro, " + _FOTO + " AS foto "
            "FROM conversaciones c "
            "JOIN publicaciones p ON p.id = c.publicacion_id "
            "JOIN users u ON u.id = CASE WHEN c.comprador_id = %s "
            "  THEN c.vendedor_id ELSE c.comprador_id END "
            "WHERE c.id = %s AND (c.comprador_id = %s OR c.vendedor_id = %s)",
            (user_id, user_id, cid, user_id, user_id),
        )
        conv = cur.fetchone()
        if not conv:
            raise SinAcceso()  # mismo error exista o no: no se revela nada
        cur.execute(
            "SELECT id, remitente_id, texto, creado_en FROM ("
            " SELECT id, remitente_id, texto, creado_en FROM mensajes "
            " WHERE conversacion_id = %s ORDER BY id DESC LIMIT 200"
            ") t ORDER BY id",
            (cid,),
        )
        filas = cur.fetchall()
        cur.execute(
            "UPDATE mensajes SET leido = TRUE "
            "WHERE conversacion_id = %s AND remitente_id <> %s AND NOT leido",
            (cid, user_id),
        )
        conn.commit()
    mensajes = [
        {
            "id": m["id"],
            "mio": m["remitente_id"] == user_id,
            "texto": m["texto"],
            "creado_en": m["creado_en"],
        }
        for m in filas
    ]
    return dict(conv), mensajes


def listar(user_id: int):
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT c.id, p.titulo, p.precio, u.nombre AS otro, " + _FOTO + " AS foto, "
            "m.texto AS ultimo, m.creado_en AS fecha, (m.remitente_id = %s) AS mio, "
            "(c.comprador_id = %s) AS soy_comprador, "
            "(SELECT count(*) FROM mensajes x WHERE x.conversacion_id = c.id "
            "  AND x.remitente_id <> %s AND NOT x.leido) AS sin_leer "
            "FROM conversaciones c "
            "JOIN publicaciones p ON p.id = c.publicacion_id "
            "JOIN users u ON u.id = CASE WHEN c.comprador_id = %s "
            "  THEN c.vendedor_id ELSE c.comprador_id END "
            "JOIN LATERAL (SELECT texto, creado_en, remitente_id FROM mensajes "
            "  WHERE conversacion_id = c.id ORDER BY id DESC LIMIT 1) m ON TRUE "
            "WHERE c.comprador_id = %s OR c.vendedor_id = %s "
            "ORDER BY m.creado_en DESC LIMIT 100",
            (user_id,) * 6,
        )
        return cur.fetchall()


def por_responder(user_id: int) -> int:
    """Conversaciones cuyo último mensaje es del otro usuario."""
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT count(*) AS n FROM conversaciones c "
            "WHERE (c.comprador_id = %s OR c.vendedor_id = %s) "
            "AND (SELECT m.remitente_id FROM mensajes m "
            "     WHERE m.conversacion_id = c.id ORDER BY m.id DESC LIMIT 1) <> %s",
            (user_id, user_id, user_id),
        )
        return cur.fetchone()["n"]


def sin_leer_total(user_id: int) -> int:
    """Mensajes del otro usuario que todavía no has leído."""
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT count(*) AS n FROM mensajes m "
            "JOIN conversaciones c ON c.id = m.conversacion_id "
            "WHERE (c.comprador_id = %s OR c.vendedor_id = %s) "
            "AND m.remitente_id <> %s AND NOT m.leido",
            (user_id, user_id, user_id),
        )
        return cur.fetchone()["n"]

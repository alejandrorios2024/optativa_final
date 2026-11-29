from psycopg2.extras import Json

from app.db import pg_conn

MAX_ACTIVAS = 100
MAX_FOTOS_SIN_PUBLICAR = 40


class FotoInvalida(Exception):
    pass


def _titulo(d) -> str:
    if d.tipo == "articulo":
        return d.titulo
    if d.tipo == "vehiculo":
        return f"{d.marca} {d.modelo} {d.anio}"[:100]
    return f"{d.tipo_propiedad} en {d.operacion.lower()}"


def _categoria(d):
    if d.tipo == "articulo":
        return d.categoria
    return "Vehículos" if d.tipo == "vehiculo" else "Propiedades"


def _estado(d):
    return d.estado if d.tipo == "articulo" else None


def _detalles(d) -> dict:
    detalles = {"respuesta_automatica": d.respuesta_automatica}
    if d.tipo == "vehiculo":
        detalles.update(
            tipo_vehiculo=d.tipo_vehiculo, anio=d.anio, marca=d.marca,
            modelo=d.modelo, propietarios=d.propietarios,
        )
    elif d.tipo == "propiedad":
        detalles.update(
            operacion=d.operacion, tipo_propiedad=d.tipo_propiedad,
            recamaras=d.recamaras, banos=d.banos, superficie_m2=d.superficie_m2,
        )
    return detalles


def guardar_publicacion(user_id: int, d):
    """Único punto de escritura de publicaciones.

    TODO (lógica de negocio): cuando se defina el diseño final, esta función
    escribirá el producto en DynamoDB, MySQL y PostgreSQL. Hoy solo usa PostgreSQL.
    Devuelve el id nuevo, o None si el usuario llegó al límite de activas.
    Lanza FotoInvalida si alguna foto no es del usuario o ya fue usada.
    """
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT count(*) AS n FROM publicaciones WHERE user_id = %s AND activa",
            (user_id,),
        )
        if cur.fetchone()["n"] >= MAX_ACTIVAS:
            return None
        cur.execute(
            "INSERT INTO publicaciones (user_id, tipo, titulo, precio, categoria, "
            "estado, descripcion, ciudad, codigo_postal, detalles) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id",
            (
                user_id, d.tipo, _titulo(d), d.precio, _categoria(d), _estado(d),
                d.descripcion, d.ciudad, d.codigo_postal, Json(_detalles(d)),
            ),
        )
        nuevo = cur.fetchone()["id"]
        for orden, nombre in enumerate(d.fotos):
            cur.execute(
                "UPDATE fotos SET publicacion_id = %s, orden = %s "
                "WHERE nombre = %s AND user_id = %s AND publicacion_id IS NULL",
                (nuevo, orden, nombre, user_id),
            )
            if cur.rowcount != 1:
                conn.rollback()
                raise FotoInvalida()
        conn.commit()
    return nuevo


def puede_subir_foto(user_id: int) -> bool:
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT count(*) AS n FROM fotos "
            "WHERE user_id = %s AND publicacion_id IS NULL",
            (user_id,),
        )
        return cur.fetchone()["n"] < MAX_FOTOS_SIN_PUBLICAR


def registrar_foto(user_id: int, nombre: str) -> None:
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO fotos (user_id, nombre) VALUES (%s, %s)", (user_id, nombre)
        )
        conn.commit()


def listar_mias(user_id: int):
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT p.id, p.tipo, p.titulo, p.precio, p.categoria, p.estado, "
            "p.ciudad, p.codigo_postal, p.creado_en, "
            "(SELECT f.nombre FROM fotos f WHERE f.publicacion_id = p.id "
            " ORDER BY f.orden LIMIT 1) AS foto "
            "FROM publicaciones p WHERE p.user_id = %s AND p.activa "
            "ORDER BY p.creado_en DESC LIMIT 100",
            (user_id,),
        )
        return cur.fetchall()


def contar_activas(user_id: int) -> int:
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT count(*) AS n FROM publicaciones WHERE user_id = %s AND activa",
            (user_id,),
        )
        return cur.fetchone()["n"]


def eliminar(user_id: int, pub_id: int) -> bool:
    """Baja lógica; solo el dueño puede eliminar su publicación."""
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            "UPDATE publicaciones SET activa = FALSE "
            "WHERE id = %s AND user_id = %s AND activa RETURNING id",
            (pub_id, user_id),
        )
        fila = cur.fetchone()
        conn.commit()
    return fila is not None


def _escapar_like(texto: str) -> str:
    return texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def listar_publicas(f):
    """Catálogo: publicaciones activas de todas las cuentas.

    TODO (lógica de negocio): cuando se defina el diseño final, esta lectura puede
    pasar a DynamoDB. Hoy lee de PostgreSQL. Solo hay fragmentos fijos de SQL;
    todo valor del usuario va como parámetro.
    """
    donde, params = ["p.activa"], []
    if f.categoria:
        donde.append("p.categoria = %s")
        params.append(f.categoria)
    if f.q:
        donde.append("LOWER(p.titulo) LIKE %s")
        params.append(f"%{_escapar_like(f.q.lower())}%")
    if f.precio_min is not None:
        donde.append("p.precio >= %s")
        params.append(f.precio_min)
    if f.precio_max is not None:
        donde.append("p.precio <= %s")
        params.append(f.precio_max)

    sql = (
        "SELECT p.id, p.tipo, p.titulo, p.precio, p.categoria, p.estado, "
        "p.ciudad, p.codigo_postal, p.creado_en, u.nombre AS vendedor, "
        "(SELECT fo.nombre FROM fotos fo WHERE fo.publicacion_id = p.id "
        " ORDER BY fo.orden LIMIT 1) AS foto "
        "FROM publicaciones p JOIN users u ON u.id = p.user_id "
        "WHERE " + " AND ".join(donde) +
        " ORDER BY p.creado_en DESC, p.id DESC LIMIT %s OFFSET %s"
    )
    params += [f.limite, (f.pagina - 1) * f.limite]

    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute(sql, params)
        return cur.fetchall()


def detalle_publicacion(pub_id: int, user_id: int):
    """Detalle de una publicación activa (no expone el id ni los datos de contacto del dueño)."""
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT p.id, p.user_id, p.tipo, p.titulo, p.precio, p.categoria, p.estado, "
            "p.descripcion, p.ciudad, p.codigo_postal, p.detalles, p.creado_en, "
            "u.nombre AS vendedor "
            "FROM publicaciones p JOIN users u ON u.id = p.user_id "
            "WHERE p.id = %s AND p.activa",
            (pub_id,),
        )
        fila = cur.fetchone()
        if not fila:
            return None
        cur.execute(
            "SELECT nombre FROM fotos WHERE publicacion_id = %s ORDER BY orden", (pub_id,)
        )
        fotos = [r["nombre"] for r in cur.fetchall()]
    datos = dict(fila)
    detalles = dict(datos.get("detalles") or {})
    detalles.pop("respuesta_automatica", None)
    es_mia = datos.pop("user_id") == user_id
    datos.update(detalles=detalles, fotos=fotos, es_mia=es_mia)
    return datos

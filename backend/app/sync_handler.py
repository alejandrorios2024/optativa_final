"""Lambda marketplace-sync. Eventos: {"accion": "diagnostico" | "init" | "reconciliar"}"""
import runpy

from app.db import TABLE, get_dynamo, mysql_conn, pg_conn
from app.backfill import backfill
from app.esquema import crear_esquema
from app.publicar import publicar_productos
from app.services import productos_sync


def _probar(funcion):
    try:
        funcion()
        return {"ok": True}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {str(exc)[:150]}"}


def _pg():
    with pg_conn() as conn:
        conn.cursor().execute("SELECT 1")


def _mysql():
    with mysql_conn() as conn:
        conn.cursor().execute("SELECT 1")


def _dynamo():
    return get_dynamo().Table(TABLE).table_status


def diagnostico():
    return {"postgres": _probar(_pg), "mysql": _probar(_mysql), "dynamodb": _probar(_dynamo)}


def inicializar():
    pasos = {"productos_y_sync": _probar(crear_esquema)}
    for modulo in ("init_auth", "init_publicaciones", "init_fotos", "init_mensajes"):
        pasos[modulo] = _probar(lambda m=modulo: runpy.run_module(m, run_name="__main__"))
    return pasos


def contar(pid):
    salida = {}
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT name, price, stock FROM products WHERE id = %s", (pid,))
        fila = cur.fetchone()
        salida["postgres"] = dict(fila, price=str(fila["price"])) if fila else None
    with mysql_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT name, price, stock FROM products WHERE id = %s", (pid,))
        fila = cur.fetchone()
        salida["mysql"] = dict(fila, price=str(fila["price"])) if fila else None
    return salida


def estado():
    salida = {}
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT count(*) AS n FROM products")
        salida["postgres_filas"] = cur.fetchone()["n"]
        cur.execute("SELECT column_name AS c, data_type AS t FROM information_schema.columns "
                    "WHERE table_schema='public' AND table_name='products' ORDER BY ordinal_position")
        salida["postgres_columnas"] = [f"{r['c']}:{r['t']}" for r in cur.fetchall()]
        cur.execute("SELECT min(id) AS a, max(id) AS b FROM products")
        r = cur.fetchone()
        salida["postgres_ids"] = [r["a"], r["b"]]
    with mysql_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT count(*) AS n FROM products")
        salida["mysql_filas"] = cur.fetchone()["n"]
        cur.execute("SELECT column_name AS c, data_type AS t FROM information_schema.columns "
                    "WHERE table_schema=DATABASE() AND table_name='products' ORDER BY ordinal_position")
        salida["mysql_columnas"] = [f"{r['c']}:{r['t']}" for r in cur.fetchall()]
        cur.execute("SELECT min(id) AS a, max(id) AS b FROM products")
        r = cur.fetchone()
        salida["mysql_ids"] = [r["a"], r["b"]]
    tabla = get_dynamo().Table(TABLE)
    n, kw = 0, {"Select": "COUNT"}
    while True:
        r = tabla.scan(**kw)
        n += r["Count"]
        if "LastEvaluatedKey" not in r:
            break
        kw["ExclusiveStartKey"] = r["LastEvaluatedKey"]
    salida["dynamo_filas"] = n
    return salida


def handler(event, context):
    accion = (event or {}).get("accion", "diagnostico")
    if accion == "diagnostico":
        return diagnostico()
    if accion == "init":
        return inicializar()
    if accion == "reconciliar":
        return productos_sync.reconciliar()
    if accion == "contar":
        return contar(int(event["id"]))
    if accion == "estado":
        return estado()
    if accion == "backfill":
        return backfill(event.get("total", 1000), event.get("dry_run", True), event.get("reiniciar", False))
    if accion == "publicar_productos":
        return publicar_productos(event.get("user_id"), event.get("desde", 0),
                                  event.get("hasta", 10**12), event.get("limite", 5000),
                                  event.get("dry_run", True))
    return {"error": "acción no válida"}

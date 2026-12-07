"""Escritura de productos en PostgreSQL, MySQL y DynamoDB (saga con compensación)."""
import logging
import os
from decimal import Decimal

from botocore.exceptions import ClientError

from app.config import ES_PROD
from app.db import TABLE, get_dynamo, mysql_conn, pg_conn

log = logging.getLogger("marketplace.sync")

SQL_PG = (
    "INSERT INTO products (id, name, category, price, stock, seller) "
    "VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (id) DO NOTHING"
)
SQL_MYSQL = (
    "INSERT IGNORE INTO products (id, name, category, price, stock, seller) "
    "VALUES (%s, %s, %s, %s, %s, %s)"
)


class SincronizacionFallida(Exception):
    def __init__(self, tienda: str, quedaron_pendientes: bool):
        super().__init__(f"Falló la escritura en {tienda}")
        self.tienda = tienda
        self.quedaron_pendientes = quedaron_pendientes


def _simular_fallo(tienda: str, accion: str) -> None:
    """Solo para pruebas fuera de producción: SYNC_FALLAR_EN=dynamo o dynamo:borrar."""
    if ES_PROD:
        return
    if os.getenv("SYNC_FALLAR_EN", "") in (tienda, f"{tienda}:{accion}"):
        raise RuntimeError(f"fallo simulado en {tienda} ({accion})")


def _valores(p):
    return (p["id"], p["name"], p["category"], p["price"], p["stock"], p["seller"])


def _pg_escribir(p):
    _simular_fallo("postgres", "escribir")
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute(SQL_PG, _valores(p))
        conn.commit()


def _pg_borrar(pid):
    _simular_fallo("postgres", "borrar")
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM products WHERE id = %s", (pid,))
        conn.commit()


def _mysql_escribir(p):
    _simular_fallo("mysql", "escribir")
    with mysql_conn() as conn:
        cur = conn.cursor()
        cur.execute(SQL_MYSQL, _valores(p))
        conn.commit()


def _mysql_borrar(pid):
    _simular_fallo("mysql", "borrar")
    with mysql_conn() as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM products WHERE id = %s", (pid,))
        conn.commit()


def _dynamo_escribir(p):
    _simular_fallo("dynamo", "escribir")
    item = {**p, "price": Decimal(str(p["price"]))}  # id numérico (la tabla usa Number)
    try:
        get_dynamo().Table(TABLE).put_item(
            Item=item, ConditionExpression="attribute_not_exists(id)"
        )
    except ClientError as exc:
        if exc.response["Error"]["Code"] != "ConditionalCheckFailedException":
            raise  # si ya existía, la escritura es idempotente


def _dynamo_borrar(pid):
    _simular_fallo("dynamo", "borrar")
    get_dynamo().Table(TABLE).delete_item(Key={"id": pid})


TIENDAS = [
    ("postgres", _pg_escribir, _pg_borrar),
    ("mysql", _mysql_escribir, _mysql_borrar),
    ("dynamo", _dynamo_escribir, _dynamo_borrar),
]
_BORRAR = {nombre: borrar for nombre, _, borrar in TIENDAS}


def _nuevo_id() -> int:
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT nextval('products_id_seq') AS id")
        pid = cur.fetchone()["id"]
        conn.commit()
    return pid


def _vendedor(user_id: int) -> str:
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT nombre FROM users WHERE id = %s", (user_id,))
        fila = cur.fetchone()
    return (fila["nombre"] if fila else "Vendedor")[:80]


def _registrar_pendiente(pid: int, tienda: str, error: str) -> None:
    try:
        with pg_conn() as conn:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO sync_pendientes (producto_id, tienda, error) "
                "VALUES (%s, %s, %s) "
                "ON CONFLICT (producto_id, tienda) DO UPDATE SET error = EXCLUDED.error",
                (pid, tienda, error[:300]),
            )
            conn.commit()
    except Exception:
        log.error("PENDIENTE_SIN_REGISTRAR producto=%s tienda=%s", pid, tienda)


def _compensar(pid: int, intentadas: list) -> bool:
    """Borra en orden inverso. Devuelve True si algún borrado falló (quedó pendiente)."""
    quedaron = False
    for nombre, borrar in reversed(intentadas):
        try:
            borrar(pid)
        except Exception as exc:
            quedaron = True
            log.exception("No se pudo compensar %s en %s", pid, nombre)
            _registrar_pendiente(pid, nombre, f"{type(exc).__name__}: {exc}")
    return quedaron


def crear_producto(user_id: int, datos) -> dict:
    try:
        pid = _nuevo_id()
        vendedor = _vendedor(user_id)
    except Exception as exc:
        log.exception("No se pudo preparar el producto")
        raise SincronizacionFallida("postgres", False) from exc

    producto = {
        "id": pid, "name": datos.name, "category": datos.category,
        "price": datos.price, "stock": datos.stock, "seller": vendedor,
    }
    escritas = []
    for nombre, escribir, borrar in TIENDAS:
        try:
            escribir(producto)
            escritas.append((nombre, borrar))
        except Exception as exc:
            log.exception("Falló %s al crear el producto %s", nombre, pid)
            pendientes = _compensar(pid, escritas + [(nombre, borrar)])
            raise SincronizacionFallida(nombre, pendientes) from exc
    return producto


def reconciliar(limite: int = 50) -> dict:
    """Reintenta los borrados que quedaron pendientes."""
    resultado = {"resueltos": 0, "fallidos": 0}
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT id, producto_id, tienda FROM sync_pendientes ORDER BY id LIMIT %s",
            (limite,),
        )
        for fila in cur.fetchall():
            try:
                _BORRAR[fila["tienda"]](fila["producto_id"])
                cur.execute("DELETE FROM sync_pendientes WHERE id = %s", (fila["id"],))
                resultado["resueltos"] += 1
            except Exception as exc:
                cur.execute(
                    "UPDATE sync_pendientes SET intentos = intentos + 1, error = %s "
                    "WHERE id = %s",
                    (type(exc).__name__, fila["id"]),
                )
                resultado["fallidos"] += 1
        conn.commit()
    return resultado

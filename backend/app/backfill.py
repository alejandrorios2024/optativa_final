"""Carga masiva de productos de ejemplo en PostgreSQL, MySQL y DynamoDB."""
import logging
import time
from typing import get_args

from boto3.dynamodb.conditions import Attr
from psycopg2.extras import execute_values

from app.catalogo import generar
from app.db import TABLE, get_dynamo, mysql_conn, pg_conn
from app.schemas import Categoria
from app.schemas_publicaciones import TITULO_RE

log = logging.getLogger("marketplace.backfill")
ID_BASE = 2_000_000
LOTE = 500
CAMPOS = ("id", "name", "category", "price", "stock", "seller")
COLS = "(id, name, category, price, stock, seller)"


def _valida(f):
    return (
        TITULO_RE.fullmatch(f["name"]) is not None
        and f["category"] in get_args(Categoria)
        and isinstance(f["price"], int) and 0 <= f["price"] <= 100_000_000
        and isinstance(f["stock"], int) and 0 <= f["stock"] <= 1_000_000
        and 0 < len(f["seller"]) <= 80
    )


def _contar(a, b):
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT count(*) AS n FROM products WHERE id BETWEEN %s AND %s", (a, b))
        pg = cur.fetchone()["n"]
    with mysql_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT count(*) AS n FROM products WHERE id BETWEEN %s AND %s", (a, b))
        my = cur.fetchone()["n"]
    tabla = get_dynamo().Table(TABLE)
    dy, kw = 0, {"Select": "COUNT", "FilterExpression": Attr("id").between(a, b)}
    while True:
        r = tabla.scan(**kw)
        dy += r["Count"]
        if "LastEvaluatedKey" not in r:
            break
        kw["ExclusiveStartKey"] = r["LastEvaluatedKey"]
    return {"postgres": pg, "mysql": my, "dynamo": dy}


def _borrar(a, b):
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM products WHERE id BETWEEN %s AND %s", (a, b))
        conn.commit()
    with mysql_conn() as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM products WHERE id BETWEEN %s AND %s", (a, b))
        conn.commit()
    with get_dynamo().Table(TABLE).batch_writer() as bw:
        for i in range(a, b + 1):
            bw.delete_item(Key={"id": i})


def _cargar(filas):
    t0 = time.time()
    datos = [tuple(f[k] for k in CAMPOS) for f in filas]
    with pg_conn() as conn:
        cur = conn.cursor()
        for i in range(0, len(datos), LOTE):
            execute_values(
                cur, f"INSERT INTO products {COLS} VALUES %s ON CONFLICT (id) DO NOTHING",
                datos[i:i + LOTE],
            )
            conn.commit()
    t_pg = time.time() - t0
    with mysql_conn() as conn:
        cur = conn.cursor()
        for i in range(0, len(datos), LOTE):
            cur.executemany(
                f"INSERT IGNORE INTO products {COLS} VALUES (%s, %s, %s, %s, %s, %s)",
                datos[i:i + LOTE],
            )
            conn.commit()
    t_my = time.time() - t0 - t_pg
    with get_dynamo().Table(TABLE).batch_writer(overwrite_by_pkeys=["id"]) as bw:
        for f in filas:
            bw.put_item(Item=dict(f))
    t_dy = time.time() - t0 - t_pg - t_my
    return {"postgres": round(t_pg, 1), "mysql": round(t_my, 1), "dynamo": round(t_dy, 1)}


def backfill(total=1000, dry_run=True, reiniciar=False):
    total = max(1, min(int(total), 50_000))
    a, b = ID_BASE, ID_BASE + total - 1
    filas = list(generar(total, ID_BASE))
    buenas = [f for f in filas if _valida(f)]
    informe = {
        "total": total,
        "validas": len(buenas),
        "rechazadas": len(filas) - len(buenas),
        "rango_ids": [a, b],
        "nombres_distintos": len({f["name"] for f in buenas}),
        "ya_existentes_antes": _contar(a, b),
        "ejemplos": buenas[:4],
    }
    if dry_run:
        informe["dry_run"] = True
        return informe
    if reiniciar:
        _borrar(a, b)
        informe["reiniciado"] = True
    informe["segundos"] = _cargar(buenas)
    despues = _contar(a, b)
    informe["despues"] = despues
    informe["sincronizado"] = all(v == len(buenas) for v in despues.values())
    return informe

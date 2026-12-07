import time
from decimal import Decimal
from typing import Annotated

from boto3.dynamodb.conditions import Attr
from fastapi import APIRouter, Depends, HTTPException, Query

from app.db import TABLE, get_dynamo, mysql_conn, pg_conn
from app.schemas import FiltrosProductos
from app.schemas_productos import ProductoIn
from app.security import usuario_actual
from app.services import productos_sync

router = APIRouter(prefix="/products", tags=["products"])

MAX_PAGINAS_SCAN = 25


def _escapar_like(texto: str) -> str:
    return texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _consultar_sql(f: FiltrosProductos, offset: int):
    # Solo fragmentos fijos de SQL; todo valor del usuario va como parámetro.
    where, params = [], []
    if f.categoria:
        where.append("category = %s")
        params.append(f.categoria)
    if f.q:
        where.append("LOWER(name) LIKE %s")
        params.append(f"%{_escapar_like(f.q.lower())}%")
    if f.precio_min is not None:
        where.append("price >= %s")
        params.append(f.precio_min)
    if f.precio_max is not None:
        where.append("price <= %s")
        params.append(f.precio_max)

    sql = "SELECT id, name, category, price, stock, seller FROM products"
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY id LIMIT %s OFFSET %s"
    params += [f.limite, offset]

    contexto = mysql_conn if f.db == "mysql" else pg_conn
    with contexto() as conn:
        cur = conn.cursor()
        cur.execute(sql, params)
        return cur.fetchall()


def _consultar_dynamo(f: FiltrosProductos, offset: int):
    condiciones = []
    if f.categoria:
        condiciones.append(Attr("category").eq(f.categoria))
    if f.q:
        condiciones.append(Attr("name").contains(f.q))
    if f.precio_min is not None:
        condiciones.append(Attr("price").gte(Decimal(f.precio_min)))
    if f.precio_max is not None:
        condiciones.append(Attr("price").lte(Decimal(f.precio_max)))

    kwargs = {}
    if condiciones:
        filtro = condiciones[0]
        for c in condiciones[1:]:
            filtro = filtro & c
        kwargs["FilterExpression"] = filtro

    tabla = get_dynamo().Table(TABLE)
    necesarios = offset + f.limite
    items, clave = [], None
    for _ in range(MAX_PAGINAS_SCAN):
        if clave:
            kwargs["ExclusiveStartKey"] = clave
        r = tabla.scan(**kwargs)
        items.extend(r["Items"])
        clave = r.get("LastEvaluatedKey")
        if not clave or len(items) >= necesarios:
            break
    return items[offset : offset + f.limite]


@router.get("")
def listar(
    f: Annotated[FiltrosProductos, Query()],
    _usuario: int = Depends(usuario_actual),
):
    inicio = time.perf_counter()
    offset = (f.pagina - 1) * f.limite
    datos = (
        _consultar_dynamo(f, offset) if f.db == "dynamo" else _consultar_sql(f, offset)
    )
    return {
        "db": f.db,
        "ms": round((time.perf_counter() - inicio) * 1000, 2),
        "pagina": f.pagina,
        "resultados": datos,
    }


@router.post("", status_code=201)
def crear(datos: ProductoIn, usuario: int = Depends(usuario_actual)):
    try:
        return productos_sync.crear_producto(usuario, datos)
    except productos_sync.SincronizacionFallida:
        raise HTTPException(status_code=502, detail="No se pudo guardar en todas las bases")

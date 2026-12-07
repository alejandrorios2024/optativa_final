from decimal import Decimal
from typing import Any
from app.db import TABLE, get_dynamo, mysql_conn, pg_conn


def _to_dynamo_item(payload: dict[str, Any]) -> dict[str, Any]:
    """Convierte tipos de Python (como float) a formatos compatibles con DynamoDB."""
    clean: dict[str, Any] = {}
    for k, v in payload.items():
        if v is None:
            continue
        if isinstance(v, float):
            clean[k] = Decimal(str(v))
        else:
            clean[k] = v
    return clean


def crear_registro_en_tres_bd(data: dict[str, Any]) -> dict[str, Any]:
    """
    Inserta el mismo registro en MySQL, PostgreSQL y DynamoDB.
    Ajusta nombres de tabla y columnas según tu esquema real.
    """
    # 1. MySQL
    with mysql_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO products (id, name, price, description)
                VALUES (%s, %s, %s, %s)
                """,
                (data["id"], data["name"], data["price"], data.get("description", "")),
            )
        conn.commit()

    # 2. PostgreSQL
    with pg_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO products (id, name, price, description)
                VALUES (%s, %s, %s, %s)
                """,
                (data["id"], data["name"], data["price"], data.get("description", "")),
            )
        conn.commit()

    # 3. DynamoDB
    dynamo = get_dynamo()
    table = dynamo.Table(TABLE)
    item = _to_dynamo_item(data)
    table.put_item(Item=item)

    return {"status": "ok", "id": data["id"], "dynamo_table": TABLE}

import json
import os
from decimal import Decimal
from typing import Any

import boto3
import psycopg2
import pymysql
from psycopg2.extras import RealDictCursor

AWS_REGION = os.getenv("AWS_REGION", "us-east-2")
DYNAMO_TABLE = os.getenv("DYNAMO_TABLE", "products")

MYSQL_HOST = os.getenv("MYSQL_HOST", "marketplace-mysql.c5sigusss5ix.us-east-2.rds.amazonaws.com")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
MYSQL_DB = os.getenv("MYSQL_DB", "marketplace")

PG_HOST = os.getenv("PG_HOST", "marketplace-postgres.c5sigusss5ix.us-east-2.rds.amazonaws.com")
PG_PORT = int(os.getenv("PG_PORT", "5432"))
PG_USER = os.getenv("PG_USER", "")
PG_PASSWORD = os.getenv("PG_PASSWORD", "")
PG_DB = os.getenv("PG_DB", "marketplace")


def _to_dynamo_item(payload: dict[str, Any]) -> dict[str, Any]:
    item: dict[str, Any] = {}
    for k, v in payload.items():
        if v is None:
            continue
        if isinstance(v, float):
            item[k] = Decimal(str(v))
        else:
            item[k] = v
    return item


def _insert_mysql(data: dict[str, Any]) -> None:
    conn = pymysql.connect(
        host=MYSQL_HOST,
        port=MYSQL_PORT,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DB,
        cursorclass=pymysql.cursors.DictCursor,
        connect_timeout=5,
    )
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO products (id, name, price, description)
                VALUES (%s, %s, %s, %s)
                """,
                (data["id"], data["name"], data["price"], data.get("description", "")),
            )
        conn.commit()
    finally:
        conn.close()


def _insert_postgres(data: dict[str, Any]) -> None:
    conn = psycopg2.connect(
        host=PG_HOST,
        port=PG_PORT,
        dbname=PG_DB,
        user=PG_USER,
        password=PG_PASSWORD,
        sslmode=os.getenv("PG_SSLMODE", "require"),
        cursor_factory=RealDictCursor,
        connect_timeout=5,
    )
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO products (id, name, price, description)
                VALUES (%s, %s, %s, %s)
                """,
                (data["id"], data["name"], data["price"], data.get("description", "")),
            )
        conn.commit()
    finally:
        conn.close()


def _insert_dynamo(data: dict[str, Any]) -> None:
    dynamo = boto3.resource("dynamodb", region_name=AWS_REGION)
    table = dynamo.Table(DYNAMO_TABLE)
    table.put_item(Item=_to_dynamo_item(data))


def lambda_handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    body = event
    if isinstance(event.get("body"), str):
        body = json.loads(event["body"])

    record = {
        "id": body["id"],
        "name": body["name"],
        "price": body["price"],
        "description": body.get("description", ""),
    }

    _insert_mysql(record)
    _insert_postgres(record)
    _insert_dynamo(record)

    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"status": "ok", "id": record["id"], "dynamo_table": DYNAMO_TABLE}),
    }

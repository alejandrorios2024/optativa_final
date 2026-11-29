import os
from contextlib import contextmanager

import boto3
import psycopg2
import pymysql
from psycopg2.extras import RealDictCursor

import app.config  # noqa: F401  (carga el .env)

TABLE = os.getenv("DYNAMO_TABLE", "products")


def get_mysql():
    """Conexión simple (la usa seed.py; ciérrala tú)."""
    ca = os.getenv("MYSQL_SSL_CA")
    return pymysql.connect(
        host=os.getenv("MYSQL_HOST"),
        port=int(os.getenv("MYSQL_PORT", 3306)),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DB"),
        ssl={"ca": ca} if ca else None,
        cursorclass=pymysql.cursors.DictCursor,
        connect_timeout=5,
    )


def get_pg():
    return psycopg2.connect(
        os.getenv("PG_DSN"), cursor_factory=RealDictCursor, connect_timeout=5
    )


@contextmanager
def mysql_conn():
    conn = get_mysql()
    try:
        yield conn
    finally:
        conn.close()


@contextmanager
def pg_conn():
    conn = get_pg()
    try:
        yield conn
    finally:
        conn.close()


def get_dynamo():
    kwargs = {"region_name": os.getenv("AWS_REGION", "us-east-1")}
    if os.getenv("DYNAMO_ENDPOINT"):  # solo local; en AWS usa el rol IAM
        kwargs.update(
            endpoint_url=os.getenv("DYNAMO_ENDPOINT"),
            aws_access_key_id="x",
            aws_secret_access_key="x",
        )
    return boto3.resource("dynamodb", **kwargs)

import os
from contextlib import contextmanager
from pathlib import Path

import boto3
import psycopg2
import pymysql
from psycopg2.extras import RealDictCursor

from app.config import (
    AWS_REGION,
    DYNAMO_TABLE,
    ES_PROD,
    MYSQL_SECRET_ID,
    PG_SECRET_ID,
    get_secret_json,
)

TABLE = DYNAMO_TABLE


def _usar_secretos() -> bool:
    return os.getenv("USE_SECRETS_MANAGER", "false").lower() == "true"


def _ca():
    """Certificado raíz de RDS para verificar TLS (None si no está)."""
    ruta = os.getenv("RDS_CA_BUNDLE") or str(Path(__file__).parent / "certs" / "global-bundle.pem")
    return ruta if Path(ruta).is_file() else None


def _credenciales(prefijo, secreto, puerto, dbname):
    host = os.getenv(f"{prefijo}_HOST")
    if _usar_secretos() and secreto:
        datos = get_secret_json(secreto)
        usuario, clave = datos["username"], datos["password"]
        host = datos.get("host") or host
    else:
        usuario = os.getenv(f"{prefijo}_USER")
        clave = os.getenv(f"{prefijo}_PASSWORD")
    if not (host and usuario and clave):
        raise RuntimeError(
            f"Faltan credenciales de {prefijo}: define {prefijo}_HOST, {prefijo}_USER y {prefijo}_PASSWORD"
        )
    return {
        "host": host,
        "port": int(os.getenv(f"{prefijo}_PORT", puerto)),
        "user": usuario,
        "password": clave,
        "dbname": os.getenv(f"{prefijo}_DB", dbname),
    }


def _exigir_ca(ca):
    if ES_PROD and not ca:
        raise RuntimeError("Falta el certificado de RDS (app/certs/global-bundle.pem o RDS_CA_BUNDLE)")


def get_mysql():
    c = _credenciales("MYSQL", MYSQL_SECRET_ID, 3306, "marketplace")
    ca = _ca()
    _exigir_ca(ca)
    extra = {"ssl_ca": ca, "ssl_verify_cert": True, "ssl_verify_identity": True} if ca else {}
    return pymysql.connect(
        host=c["host"], port=c["port"], user=c["user"], password=c["password"],
        database=c["dbname"], cursorclass=pymysql.cursors.DictCursor,
        connect_timeout=5, **extra,
    )


def get_pg():
    dsn = os.getenv("PG_DSN")
    if dsn and not _usar_secretos():  # desarrollo local
        return psycopg2.connect(dsn, cursor_factory=RealDictCursor, connect_timeout=5)
    c = _credenciales("PG", PG_SECRET_ID, 5432, "marketplace")
    ca = _ca()
    _exigir_ca(ca)
    extra = {"sslmode": "verify-full", "sslrootcert": ca} if ca else {"sslmode": "require"}
    return psycopg2.connect(
        host=c["host"], port=c["port"], dbname=c["dbname"], user=c["user"],
        password=c["password"], cursor_factory=RealDictCursor,
        connect_timeout=5, **extra,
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
    kwargs = {"region_name": os.getenv("AWS_REGION", AWS_REGION)}
    if os.getenv("DYNAMO_ENDPOINT"):  # solo local; en AWS usa el rol IAM
        kwargs.update(
            endpoint_url=os.getenv("DYNAMO_ENDPOINT"),
            aws_access_key_id="x",
            aws_secret_access_key="x",
        )
    return boto3.resource("dynamodb", **kwargs)

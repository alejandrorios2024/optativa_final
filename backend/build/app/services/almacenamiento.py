"""Almacenamiento de fotos: disco en local, S3 en AWS (ENV=prod o USAR_S3=true)."""
import os
from pathlib import Path

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

from app.config import AWS_REGION, ES_PROD, S3_BUCKET_FOTOS

USAR_S3 = os.getenv("USAR_S3", "true" if ES_PROD else "false").lower() == "true"
RUTA = Path(os.getenv("FOTOS_DIR", Path(__file__).resolve().parents[2] / "uploads"))
PREFIJO = "fotos/"

_s3 = None


def _cliente():
    global _s3
    if _s3 is None:
        _s3 = boto3.client(
            "s3", region_name=AWS_REGION,
            config=Config(connect_timeout=5, read_timeout=15, retries={"max_attempts": 2}),
        )
    return _s3


def _validar(archivo: str) -> None:
    if not archivo or "/" in archivo or "\\" in archivo or archivo.startswith("."):
        raise ValueError("Ruta no permitida")


def _destino(archivo: str) -> Path:
    _validar(archivo)
    destino = (RUTA / archivo).resolve()
    if destino.parent != RUTA.resolve():
        raise ValueError("Ruta no permitida")
    return destino


def guardar(archivo: str, contenido: bytes) -> None:
    _validar(archivo)
    if USAR_S3:
        _cliente().put_object(
            Bucket=S3_BUCKET_FOTOS, Key=PREFIJO + archivo,
            Body=contenido, ContentType="image/jpeg",
        )
        return
    RUTA.mkdir(parents=True, exist_ok=True)
    _destino(archivo).write_bytes(contenido)


def leer(archivo: str):
    _validar(archivo)
    if USAR_S3:
        try:
            return _cliente().get_object(Bucket=S3_BUCKET_FOTOS, Key=PREFIJO + archivo)["Body"].read()
        except ClientError as exc:
            if exc.response["Error"]["Code"] in ("NoSuchKey", "404"):
                return None
            raise
    destino = _destino(archivo)
    return destino.read_bytes() if destino.is_file() else None

"""Almacenamiento de fotos.

TODO (AWS): en Lambda no hay disco persistente. Al publicar, cambia guardar() y
leer() para usar S3 (misma firma) y, para fotos grandes, subidas con URL prefirmada.
"""
import os
from pathlib import Path

import app.config  # noqa: F401  (carga el .env)

RUTA = Path(os.getenv("FOTOS_DIR", Path(__file__).resolve().parents[2] / "uploads"))


def _destino(archivo: str) -> Path:
    destino = (RUTA / archivo).resolve()
    if destino.parent != RUTA.resolve():
        raise ValueError("Ruta no permitida")
    return destino


def guardar(archivo: str, contenido: bytes) -> None:
    RUTA.mkdir(parents=True, exist_ok=True)
    _destino(archivo).write_bytes(contenido)


def leer(archivo: str):
    destino = _destino(archivo)
    return destino.read_bytes() if destino.is_file() else None

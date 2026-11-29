"""Proxy de fotos: el navegador pide /media/... al frontend, nunca a la API."""
import re

from fastapi import HTTPException, Response
from nicegui import app

from core.api_client import descargar

_PATRON = re.compile(r"^[0-9a-f]{32}(_m)?\.jpg$")


@app.get("/media/{archivo}")
async def media(archivo: str):
    if not _PATRON.fullmatch(archivo):
        raise HTTPException(status_code=404)
    codigo, contenido = await descargar(f"/publicaciones/fotos/{archivo}")
    if codigo != 200:
        raise HTTPException(status_code=404)
    return Response(
        content=contenido,
        media_type="image/jpeg",
        headers={"Cache-Control": "public, max-age=86400"},
    )

import os
import sys

from starlette.middleware.base import BaseHTTPMiddleware

ES_PROD = os.getenv("ENV") == "prod"


class CabecerasSeguras(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        respuesta = await call_next(request)
        respuesta.headers["X-Content-Type-Options"] = "nosniff"
        respuesta.headers["X-Frame-Options"] = "DENY"
        respuesta.headers["Referrer-Policy"] = "no-referrer"
        if ES_PROD:
            respuesta.headers["Strict-Transport-Security"] = (
                "max-age=63072000; includeSubDomains"
            )
        return respuesta


def obtener_secreto() -> str:
    secreto = os.getenv("STORAGE_SECRET", "")
    if ES_PROD:
        if len(secreto) < 32:
            sys.exit("STORAGE_SECRET debe tener al menos 32 caracteres en producción")
        if not os.getenv("API_URL", "").startswith("https://"):
            sys.exit("API_URL debe usar https:// en producción")
    return secreto or "solo-desarrollo-no-usar-en-prod"

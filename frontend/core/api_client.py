import os

import httpx

API_URL = os.getenv("API_URL", "http://localhost:8080").rstrip("/")
_cliente = httpx.AsyncClient(base_url=API_URL, timeout=10.0, follow_redirects=False)

_MENSAJES = {
    0: "No se pudo conectar con el servidor",
    401: "Datos incorrectos",
    409: "No fue posible crear la cuenta con esos datos",
    413: "La foto es demasiado grande (máximo 5 MB)",
    422: "Revisa los datos ingresados",
    429: "Demasiados intentos. Intenta más tarde",
}


def mensaje_error(estado: int) -> str:
    """Mensajes fijos: nunca se muestra texto crudo del servidor."""
    return _MENSAJES.get(estado, "Ocurrió un error. Intenta de nuevo")


async def solicitar(metodo, ruta, *, json=None, params=None, token=None,
                    archivos=None, timeout=None):
    cabeceras = {"Authorization": f"Bearer {token}"} if token else {}
    extra = {"timeout": timeout} if timeout else {}
    try:
        r = await _cliente.request(
            metodo, ruta, json=json, params=params, headers=cabeceras,
            files=archivos, **extra,
        )
    except httpx.HTTPError:
        return 0, {}
    try:
        datos = r.json()
    except ValueError:
        datos = {}
    return r.status_code, datos if isinstance(datos, dict) else {}


async def descargar(ruta: str):
    """Descarga binaria (para el proxy de fotos)."""
    try:
        r = await _cliente.get(ruta)
    except httpx.HTTPError:
        return 0, b""
    return r.status_code, r.content

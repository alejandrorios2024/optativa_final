from core.api_client import solicitar


async def iniciar(token: str, pub_id, texto: str):
    codigo, datos = await solicitar(
        "POST", "/mensajes/iniciar", token=token,
        json={"publicacion_id": int(pub_id), "texto": texto},
    )
    return codigo, datos.get("conversacion_id")


async def conversaciones(token: str):
    codigo, datos = await solicitar("GET", "/mensajes/conversaciones", token=token)
    return codigo, (datos.get("resultados", []) if codigo == 200 else [])


async def conversacion(token: str, cid):
    return await solicitar("GET", f"/mensajes/conversaciones/{int(cid)}", token=token)


async def enviar(token: str, cid, texto: str) -> int:
    codigo, _ = await solicitar(
        "POST", f"/mensajes/conversaciones/{int(cid)}/mensajes",
        token=token, json={"texto": texto},
    )
    return codigo


async def resumen(token: str):
    """Devuelve (por_responder, sin_leer)."""
    codigo, datos = await solicitar("GET", "/mensajes/resumen", token=token)
    if codigo != 200:
        return 0, 0
    return int(datos.get("por_responder", 0)), int(datos.get("sin_leer", 0))


async def por_responder(token: str) -> int:
    por_responder_, _ = await resumen(token)
    return por_responder_

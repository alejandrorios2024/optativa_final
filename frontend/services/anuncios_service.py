from core.api_client import solicitar


async def detalle(token: str, pub_id):
    codigo, datos = await solicitar("GET", f"/publicaciones/{int(pub_id)}", token=token)
    return codigo, datos

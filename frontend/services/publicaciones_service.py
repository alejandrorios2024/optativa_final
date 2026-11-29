from core.api_client import solicitar


async def subir_fotos(token: str, fotos: list):
    """Sube las fotos una por una. Devuelve (codigo, nombres en el mismo orden)."""
    nombres = []
    for i, (mime, original, _miniatura) in enumerate(fotos):
        codigo, datos = await solicitar(
            "POST", "/publicaciones/fotos", token=token,
            archivos={"archivo": (f"foto{i}", original, mime)}, timeout=60,
        )
        if codigo != 201 or "nombre" not in datos:
            return (codigo if codigo != 201 else 500), []
        nombres.append(datos["nombre"])
    return 201, nombres


async def crear(token: str, datos: dict) -> int:
    codigo, _ = await solicitar("POST", "/publicaciones", json=datos, token=token)
    return codigo


async def crear_con_fotos(token: str, fotos: list, datos: dict) -> int:
    """Sube las fotos y luego crea la publicación con sus nombres."""
    if fotos:
        codigo, nombres = await subir_fotos(token, fotos)
        if codigo != 201:
            return codigo
        datos = {**datos, "fotos": nombres}
    return await crear(token, datos)


async def mias(token: str):
    codigo, datos = await solicitar("GET", "/publicaciones/mias", token=token)
    return codigo, (datos.get("resultados", []) if codigo == 200 else [])


async def resumen(token: str):
    codigo, datos = await solicitar("GET", "/publicaciones/resumen", token=token)
    return codigo, (int(datos.get("activas", 0)) if codigo == 200 else 0)


async def eliminar(token: str, pub_id) -> int:
    codigo, _ = await solicitar(
        "DELETE", f"/publicaciones/{int(pub_id)}", token=token
    )
    return codigo

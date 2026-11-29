import uuid
from typing import Annotated

from fastapi import (
    APIRouter, Depends, File, HTTPException, Path, Query, Request, Response,
    UploadFile,
)

from app.schemas_publicaciones import FiltrosCatalogo, PublicacionIn
from app.security import usuario_actual
from app.services import almacenamiento, imagenes
from app.services import publicaciones as servicio

router = APIRouter(prefix="/publicaciones", tags=["publicaciones"])

MAX_BYTES = 5 * 1024 * 1024


@router.post("", status_code=201)
def crear(datos: PublicacionIn, usuario: int = Depends(usuario_actual)):
    try:
        nuevo = servicio.guardar_publicacion(usuario, datos)
    except servicio.FotoInvalida:
        raise HTTPException(status_code=422, detail="Fotos no válidas")
    if nuevo is None:
        raise HTTPException(status_code=429, detail="Límite de publicaciones activas")
    return {"id": nuevo}


@router.post("/fotos", status_code=201)
def subir_foto(
    request: Request,
    archivo: UploadFile = File(...),
    usuario: int = Depends(usuario_actual),
):
    declarado = request.headers.get("content-length", "")
    if declarado.isdigit() and int(declarado) > MAX_BYTES + 1_048_576:
        raise HTTPException(status_code=413, detail="Archivo demasiado grande")
    if not servicio.puede_subir_foto(usuario):
        raise HTTPException(status_code=429, detail="Demasiadas fotos sin publicar")

    datos = archivo.file.read(MAX_BYTES + 1)
    if len(datos) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="Archivo demasiado grande")
    try:
        grande, mini = imagenes.procesar(datos)
    except imagenes.ImagenInvalida:
        raise HTTPException(status_code=422, detail="Imagen no válida")

    base = uuid.uuid4().hex
    almacenamiento.guardar(f"{base}.jpg", grande)
    almacenamiento.guardar(f"{base}_m.jpg", mini)
    servicio.registrar_foto(usuario, base)
    return {"nombre": base}


@router.get("/fotos/{archivo}")
def ver_foto(archivo: Annotated[str, Path(pattern=r"^[0-9a-f]{32}(_m)?\.jpg$")]):
    contenido = almacenamiento.leer(archivo)
    if contenido is None:
        raise HTTPException(status_code=404, detail="No encontrada")
    return Response(
        content=contenido,
        media_type="image/jpeg",
        headers={"Cache-Control": "public, max-age=86400, immutable"},
    )


@router.get("/mias")
def mias(usuario: int = Depends(usuario_actual)):
    return {"resultados": servicio.listar_mias(usuario)}


@router.get("/resumen")
def resumen(usuario: int = Depends(usuario_actual)):
    return {"activas": servicio.contar_activas(usuario)}


@router.delete("/{pub_id}", status_code=204)
def borrar(
    pub_id: Annotated[int, Path(ge=1, le=9_000_000_000_000_000_000)],
    usuario: int = Depends(usuario_actual),
):
    if not servicio.eliminar(usuario, pub_id):
        raise HTTPException(status_code=404, detail="No encontrada")
    return Response(status_code=204)


@router.get("")
def catalogo(
    f: Annotated[FiltrosCatalogo, Query()],
    usuario: int = Depends(usuario_actual),
):
    return {"pagina": f.pagina, "resultados": servicio.listar_publicas(f)}


@router.get("/{pub_id}")
def detalle(
    pub_id: Annotated[int, Path(ge=1, le=9_000_000_000_000_000_000)],
    usuario: int = Depends(usuario_actual),
):
    datos = servicio.detalle_publicacion(pub_id, usuario)
    if datos is None:
        raise HTTPException(status_code=404, detail="No encontrada")
    return datos

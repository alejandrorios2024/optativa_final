from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path

from app.schemas_mensajes import IniciarIn, MensajeIn
from app.security import usuario_actual
from app.services import mensajes as servicio

router = APIRouter(prefix="/mensajes", tags=["mensajes"])

IdConversacion = Annotated[int, Path(ge=1, le=9_000_000_000_000_000_000)]


@router.post("/iniciar", status_code=201)
def iniciar(datos: IniciarIn, usuario: int = Depends(usuario_actual)):
    try:
        cid = servicio.iniciar(usuario, datos.publicacion_id, datos.texto)
    except servicio.PublicacionNoDisponible:
        raise HTTPException(status_code=404, detail="No disponible")
    except servicio.AutoMensaje:
        raise HTTPException(status_code=400, detail="No puedes escribirte a ti mismo")
    except servicio.Limite:
        raise HTTPException(status_code=429, detail="Demasiados mensajes")
    return {"conversacion_id": cid}


@router.get("/resumen")
def resumen(usuario: int = Depends(usuario_actual)):
    return {
        "por_responder": servicio.por_responder(usuario),
        "sin_leer": servicio.sin_leer_total(usuario),
    }


@router.get("/conversaciones")
def conversaciones(usuario: int = Depends(usuario_actual)):
    return {"resultados": servicio.listar(usuario)}


@router.get("/conversaciones/{cid}")
def conversacion(cid: IdConversacion, usuario: int = Depends(usuario_actual)):
    try:
        conv, mensajes = servicio.obtener(usuario, cid)
    except servicio.SinAcceso:
        raise HTTPException(status_code=404, detail="No encontrada")
    return {"conversacion": conv, "mensajes": mensajes}


@router.post("/conversaciones/{cid}/mensajes", status_code=201)
def enviar(cid: IdConversacion, datos: MensajeIn, usuario: int = Depends(usuario_actual)):
    try:
        servicio.enviar(usuario, cid, datos.texto)
    except servicio.SinAcceso:
        raise HTTPException(status_code=404, detail="No encontrada")
    except servicio.Limite:
        raise HTTPException(status_code=429, detail="Demasiados mensajes")
    return {"ok": True}

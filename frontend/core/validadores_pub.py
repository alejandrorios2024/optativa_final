"""Validaciones por lista permitida (el backend las repite)."""
import re

_TITULO = re.compile(r"^[A-Za-z0-9ÁÉÍÓÚÜÑáéíóúüñ .,'+&()/#%-]{3,100}$")
_TEXTO = re.compile(r"^[A-Za-z0-9ÁÉÍÓÚÜÑáéíóúüñ .'&/-]{1,40}$")
_CIUDAD = re.compile(r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ .'-]{2,60}$")
_CP = re.compile(r"^\d{5}$", re.ASCII)
_PROHIBIDOS = re.compile(r"[<>\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def titulo_valido(v) -> bool:
    return bool(_TITULO.fullmatch((v or "").strip()))


def texto_valido(v) -> bool:
    return bool(_TEXTO.fullmatch((v or "").strip()))


def ciudad_valida(v) -> bool:
    return bool(_CIUDAD.fullmatch((v or "").strip()))


def cp_valido(v) -> bool:
    return bool(_CP.fullmatch(v or ""))


def descripcion_valida(v) -> bool:
    v = v or ""
    return len(v) <= 1000 and not _PROHIBIDOS.search(v)

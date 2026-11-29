"""Validaciones por lista permitida (el backend las repite)."""
import re

_EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9.-]{1,190}\.[A-Za-z]{2,}$")
_TEL_RE = re.compile(r"^\d{10}$", re.ASCII)
_NOMBRE_RE = re.compile(r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ'. -]{3,80}$")
_BUSQUEDA_RE = re.compile(r"^[A-Za-z0-9ÁÉÍÓÚÜÑáéíóúüñ .+-]{2,50}$")


def correo_valido(v) -> bool:
    return bool(_EMAIL_RE.fullmatch((v or "").strip()))


def telefono_valido(v) -> bool:
    return bool(_TEL_RE.fullmatch(v or ""))


def nombre_valido(v) -> bool:
    return bool(_NOMBRE_RE.fullmatch((v or "").strip()))


def busqueda_valida(v) -> bool:
    texto = (v or "").strip()
    return texto == "" or bool(_BUSQUEDA_RE.fullmatch(texto))


def password_valida(v) -> bool:
    v = v or ""
    return (
        8 <= len(v) <= 128
        and re.search(r"[A-Za-z]", v) is not None
        and re.search(r"\d", v) is not None
    )

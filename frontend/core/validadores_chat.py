import re

_PROHIBIDOS = re.compile(r"[<>\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def mensaje_valido(v) -> bool:
    texto = (v or "").strip()
    return 1 <= len(texto) <= 1000 and not _PROHIBIDOS.search(texto)

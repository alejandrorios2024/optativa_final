import re

from nicegui import ui

from components.tarjetas_vender import ICONO_TIPO

_FOTO_RE = re.compile(r"^[0-9a-f]{32}$")


def _dinero(valor) -> str:
    try:
        return f"${int(valor):,}"
    except (TypeError, ValueError):
        return "—"


def tarjeta_anuncio(p: dict):
    """Tarjeta del catálogo, clicable. Todo se muestra como texto (nunca HTML)."""
    foto = str(p.get("foto") or "")
    destino = f"/anuncio/{int(p['id'])}"
    with ui.card().props("flat bordered").classes(
        "w-full gap-0 p-0 rounded-xl overflow-hidden cursor-pointer "
        "hover:shadow-lg transition-shadow"
    ).on("click", lambda destino=destino: ui.navigate.to(destino)):
        if _FOTO_RE.fullmatch(foto):
            ui.image(f"/media/{foto}_m.jpg").props("fit=cover ratio=1").classes("w-full")
        else:
            with ui.element("div").classes(
                "w-full aspect-square bg-indigo-50 flex items-center justify-center"
            ):
                ui.icon(ICONO_TIPO.get(p.get("tipo"), "sell"), size="56px").classes(
                    "text-primary"
                )

        with ui.column().classes("w-full gap-0 p-3"):
            ui.label(_dinero(p.get("precio"))).classes("text-xl font-bold")
            ui.label(str(p.get("titulo", ""))).classes(
                "leading-snug line-clamp-2 min-h-[2.75rem]"
            )
            ui.label(f"{p.get('ciudad', '')} · {p.get('codigo_postal', '')}").classes(
                "text-sm text-gray-500"
            )
            ui.label(str(p.get("vendedor", ""))).classes("text-xs text-gray-400 truncate w-full")

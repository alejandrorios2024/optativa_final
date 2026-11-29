import datetime as dt
import re

from nicegui import ui

_FOTO_RE = re.compile(r"^[0-9a-f]{32}$")


def hora(iso) -> str:
    try:
        fecha = dt.datetime.fromisoformat(str(iso)).astimezone()
    except ValueError:
        return ""
    hoy = dt.datetime.now().astimezone().date()
    return fecha.strftime("%H:%M") if fecha.date() == hoy else fecha.strftime("%d/%m %H:%M")


def fila_conversacion(c: dict):
    foto = str(c.get("foto") or "")
    sin_leer = int(c.get("sin_leer") or 0)
    destino = f"/chat/{int(c['id'])}"
    with ui.card().props("flat bordered").classes(
        "w-full rounded-xl p-3 cursor-pointer hover:bg-gray-50"
    ).on("click", lambda destino=destino: ui.navigate.to(destino)):
        with ui.row().classes("w-full items-center flex-nowrap gap-3"):
            if _FOTO_RE.fullmatch(foto):
                ui.image(f"/media/{foto}_m.jpg").props("fit=cover").classes(
                    "w-14 h-14 rounded-xl shrink-0"
                )
            else:
                ui.avatar("chat_bubble_outline", color="grey-3", text_color="black", size="56px")
            with ui.column().classes("grow min-w-0 gap-0"):
                with ui.row().classes("w-full items-center justify-between flex-nowrap"):
                    ui.label(str(c.get("otro", ""))).classes("font-semibold truncate")
                    ui.label(hora(c.get("fecha"))).classes("text-xs text-gray-500 shrink-0")
                ui.label(str(c.get("titulo", ""))).classes("text-xs text-gray-500 truncate w-full")
                prefijo = "Tú: " if c.get("mio") else ""
                ui.label(prefijo + str(c.get("ultimo", ""))).classes(
                    "text-sm truncate w-full" + (" font-bold" if sin_leer else "")
                )
            if sin_leer:
                ui.badge(str(sin_leer), color="red")

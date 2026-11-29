import re

from nicegui import ui

ICONO_TIPO = {"articulo": "shopping_bag", "vehiculo": "directions_car", "propiedad": "home"}
OPCIONES = [
    ("shopping_bag", "Un artículo", "/publicar/articulo"),
    ("directions_car", "Vehículo", "/publicar/vehiculo"),
    ("home", "Propiedad en venta o alquiler", "/publicar/propiedad"),
]
_FOTO_RE = re.compile(r"^[0-9a-f]{32}$")


def _dinero(valor) -> str:
    try:
        return f"${int(valor):,}"
    except (TypeError, ValueError):
        return "—"


def hoja_crear_publicacion():
    """Hoja inferior 'Crear publicación'."""
    with ui.dialog().props("position=bottom") as dialogo, ui.card().classes(
        "w-full max-w-xl mx-auto rounded-t-3xl rounded-b-none p-6 gap-2"
    ):
        ui.element("div").classes("w-14 h-1.5 rounded-full bg-gray-300 mx-auto")
        ui.label("Crear publicación").classes("text-2xl font-bold mt-2")
        for icono, texto, ruta in OPCIONES:
            with ui.row().classes(
                "w-full items-center flex-nowrap gap-4 py-2 cursor-pointer"
            ).on("click", lambda r=ruta: ui.navigate.to(r)):
                ui.avatar(icono, color="grey-3", text_color="black", size="56px")
                ui.label(texto).classes("text-xl")
    return dialogo


def tarjeta_dato(valor, etiqueta, icono=None, sub=None, estrella=False, on_click=None):
    """Tarjeta de Resumen / Rendimiento: 2 por fila en celular, flexibles en PC."""
    tarjeta = ui.card().props("flat bordered").classes(
        "w-[calc(50%-0.375rem)] md:w-auto md:grow md:basis-48 rounded-xl p-3 gap-0"
        + (" cursor-pointer hover:bg-gray-50" if on_click else "")
    )
    if on_click:
        tarjeta.on("click", on_click)
    with tarjeta:
        with ui.row().classes("w-full items-start justify-between flex-nowrap"):
            with ui.row().classes("items-center gap-1 flex-nowrap"):
                ui.label(str(valor)).classes("text-4xl font-bold")
                if estrella:
                    ui.icon("star", size="28px")
            if icono:
                ui.icon(icono, size="30px")
        ui.label(etiqueta).classes("font-semibold leading-snug")
        if sub:
            ui.label(sub).classes("text-gray-500 text-sm")


def tarjeta_publicacion(p: dict, on_borrar):
    foto = str(p.get("foto") or "")
    with ui.card().props("flat bordered").classes(
        "grow basis-72 max-w-full rounded-xl gap-1"
    ):
        with ui.row().classes("w-full items-center flex-nowrap gap-3"):
            if _FOTO_RE.fullmatch(foto):
                ui.image(f"/media/{foto}_m.jpg").props("fit=cover").classes(
                    "w-16 h-16 rounded-xl shrink-0"
                )
            else:
                ui.avatar(ICONO_TIPO.get(p.get("tipo"), "sell"), color="grey-3",
                          text_color="black", size="64px")
            with ui.column().classes("gap-0 grow min-w-0"):
                ui.label(str(p.get("titulo", ""))).classes("font-semibold truncate w-full")
                ui.label(_dinero(p.get("precio"))).classes("text-lg font-bold")
                ui.label(f"{p.get('ciudad', '')} · {p.get('codigo_postal', '')}").classes(
                    "text-sm text-gray-500"
                )
            ui.button(icon="delete_outline", on_click=lambda: on_borrar(p)).props(
                "flat round color=red"
            )

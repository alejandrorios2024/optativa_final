from contextlib import contextmanager

from nicegui import ui

from core.api_client import mensaje_error
from core.sesion import cerrar_sesion, nombre_actual

_BARRA = "background:#ffffff !important; color:#000000 !important"


@contextmanager
def pantalla_formulario(titulo: str, texto_accion: str, on_accion):
    with ui.header().classes(
        "shadow-sm items-center justify-between flex-nowrap px-2"
    ).style(_BARRA):
        ui.button(icon="close", on_click=lambda: ui.navigate.to("/vender")).props(
            "flat round color=black"
        )
        ui.label(titulo).classes("text-lg font-bold text-center grow leading-tight")
        ui.button(texto_accion, on_click=on_accion).props("flat no-caps color=primary").classes(
            "font-bold"
        )

    with ui.column().classes("w-full max-w-xl mx-auto p-4 gap-4 flex-nowrap"):
        with ui.row().classes("items-center gap-3 flex-nowrap"):
            ui.avatar("person", color="grey-4", text_color="grey-7", size="56px")
            with ui.column().classes("gap-0"):
                ui.label(nombre_actual() or "Vendedor").classes("text-lg")
                with ui.row().classes("items-center gap-1 text-gray-500 flex-nowrap"):
                    ui.label("Publicación en Marketplace ·")
                    ui.icon("storefront")
        yield


def interruptor_respuesta():
    with ui.row().classes("w-full items-start justify-between flex-nowrap gap-3"):
        ui.avatar("auto_awesome", color="grey-3", text_color="black", size="48px")
        with ui.column().classes("gap-1 grow"):
            ui.label("Responder mensajes sobre disponibilidad automáticamente").classes(
                "text-lg font-bold leading-snug"
            )
            ui.label(
                "Permite responder automáticamente a mensajes como “¿Sigue disponible?” "
                "y otros similares para ahorrar tiempo."
            ).classes("text-gray-500")
        interruptor = ui.switch()
    return interruptor


def aviso_legal():
    ui.label(
        "Los artículos del Marketplace son públicos, por lo que cualquier persona "
        "puede verlos. Las publicaciones deben cumplir las reglas de la plataforma."
    ).classes("text-sm text-gray-500")


def resultado_creacion(codigo: int):
    if codigo == 201:
        ui.notify("Publicación creada", type="positive")
        ui.navigate.to("/vender")
    elif codigo == 401:
        cerrar_sesion()
    else:
        ui.notify(mensaje_error(codigo), type="negative")


def abrir_confirmacion(titulo: str, lineas: list, on_confirmar):
    with ui.dialog() as d, ui.card().classes("w-full max-w-md gap-2"):
        ui.label("Revisa tu publicación").classes("text-xl font-bold")
        ui.label(titulo).classes("text-lg font-semibold")
        for linea in lineas:
            ui.label(linea).classes("text-gray-600")

        async def confirmar():
            d.close()
            await on_confirmar()

        with ui.row().classes("w-full justify-end gap-2 pt-2"):
            ui.button("Editar", on_click=d.close).props("flat no-caps")
            ui.button("Publicar", on_click=confirmar).props("unelevated no-caps")
    d.on("hide", d.delete)
    d.open()

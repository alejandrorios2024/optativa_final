from contextlib import contextmanager

from nicegui import ui


@contextmanager
def tarjeta_auth(titulo: str, subtitulo: str):
    with ui.column().classes("w-full min-h-screen items-center justify-center"):
        with ui.card().classes("w-96 p-8 gap-4 shadow-xl rounded-2xl"):
            ui.icon("storefront", size="48px").classes("text-primary self-center")
            ui.label(titulo).classes("text-2xl font-bold text-center w-full")
            ui.label(subtitulo).classes("text-gray-500 text-center w-full")
            yield

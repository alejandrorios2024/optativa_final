from nicegui import ui

from components.chat import fila_conversacion
from components.tarjeta_producto import estado_vacio
from components.tarjetas_vender import (
    hoja_crear_publicacion,
    tarjeta_dato,
    tarjeta_publicacion,
)
from core.api_client import mensaje_error
from core.sesion import cerrar_sesion, token_actual
from core.tema_vender import BARRA, aplicar_tema_vender
from services import mensajes_service as msg
from services import publicaciones_service as api

CHIPS = {
    "bandeja": "Bandeja de entrada",
    "publicaciones": "Tus publicaciones",
    "avisos": "Avisos",
}


@ui.page("/vender")
async def pagina_vender():
    aplicar_tema_vender()
    token = token_actual()
    if not token:
        return

    estado = {"seccion": None}
    chips = {}
    hoja = hoja_crear_publicacion()

    with ui.header().classes(
        "shadow-sm items-center justify-between flex-nowrap px-2"
    ).style(BARRA):
        ui.button(icon="arrow_back_ios_new", on_click=lambda: ui.navigate.to("/")).props(
            "flat round color=black"
        )
        ui.label("Vender").classes("text-xl font-bold")
        with ui.row().classes("gap-0 flex-nowrap"):
            ui.button(icon="add", on_click=hoja.open).props("flat round color=black")
            ui.button(icon="settings", on_click=lambda: ui.notify("Próximamente")).props(
                "flat round color=black"
            )

    with ui.column().classes("w-full max-w-3xl mx-auto p-4 gap-4 flex-nowrap"):
        with ui.row().classes("w-full flex-nowrap overflow-x-auto gap-2 pb-1"):
            for clave, texto in CHIPS.items():
                chips[clave] = ui.button(
                    texto, on_click=lambda c=clave: cambiar(c)
                ).props("rounded unelevated no-caps color=grey-3 text-color=black").classes(
                    "shrink-0"
                )

        with ui.row().classes("w-full items-center flex-nowrap gap-3"):
            ui.avatar("person", color="grey-4", text_color="grey-7", size="56px")
            ui.button("Crear publicación", icon="add", on_click=hoja.open).props(
                "unelevated rounded no-caps size=lg"
            ).classes("grow")

        contenido = ui.column().classes("w-full gap-4 flex-nowrap")

    async def pintar_resumen():
        codigo, activas = await api.resumen(token)
        if codigo == 401:
            cerrar_sesion()
            return
        por_responder = await msg.por_responder(token)
        contenido.clear()
        with contenido:
            ui.label("Resumen").classes("text-2xl font-bold")
            with ui.row().classes("w-full flex-wrap gap-3"):
                tarjeta_dato(por_responder, "Chats para responder", "chat_bubble_outline")
                tarjeta_dato(
                    activas,
                    "Publicación activa" if activas == 1 else "Publicaciones activas",
                    "sell",
                )
                tarjeta_dato(0, "Publicación para renovar", "arrow_circle_up")
            ui.label("Rendimiento").classes("text-2xl font-bold mt-2")
            with ui.row().classes("w-full flex-wrap gap-3"):
                tarjeta_dato(0, "Clics en publicaciones", sub="Últimos 7 días")
                tarjeta_dato(0, "Calificación como vendedor", sub="0 calificaciones",
                             estrella=True)
                tarjeta_dato(0, "Nuevos seguidores", sub="Últimos 7 días")

    async def pintar_bandeja():
        codigo, lista = await msg.conversaciones(token)
        if codigo == 401:
            cerrar_sesion()
            return
        contenido.clear()
        with contenido:
            ui.label("Bandeja de entrada").classes("text-2xl font-bold")
            if codigo != 200:
                estado_vacio("No se pudieron cargar tus mensajes",
                             "Intenta de nuevo en unos momentos.", "cloud_off")
            elif not lista:
                estado_vacio("Aún no tienes mensajes",
                             "Cuando alguien te escriba sobre una publicación, aparecerá aquí.",
                             "chat_bubble_outline")
            else:
                with ui.column().classes("w-full gap-2"):
                    for c in lista:
                        fila_conversacion(c)

    async def confirmar_borrado(p: dict):
        with ui.dialog() as d, ui.card().classes("w-full max-w-sm gap-3"):
            ui.label("¿Eliminar esta publicación?").classes("text-lg font-bold")
            ui.label(str(p.get("titulo", ""))).classes("text-gray-600")

            async def eliminar():
                d.close()
                codigo = await api.eliminar(token, p.get("id"))
                if codigo == 204:
                    ui.notify("Publicación eliminada", type="positive")
                    await pintar()
                elif codigo == 401:
                    cerrar_sesion()
                else:
                    ui.notify(mensaje_error(codigo), type="negative")

            with ui.row().classes("w-full justify-end gap-2"):
                ui.button("Cancelar", on_click=d.close).props("flat no-caps")
                ui.button("Eliminar", on_click=eliminar).props("unelevated no-caps color=red")
        d.on("hide", d.delete)
        d.open()

    async def pintar_publicaciones():
        codigo, lista = await api.mias(token)
        if codigo == 401:
            cerrar_sesion()
            return
        contenido.clear()
        with contenido:
            ui.label("Tus publicaciones").classes("text-2xl font-bold")
            if codigo != 200:
                estado_vacio("No se pudieron cargar tus publicaciones",
                             "Intenta de nuevo en unos momentos.", "cloud_off")
            elif not lista:
                estado_vacio("Aún no tienes publicaciones",
                             "Crea la primera con el botón azul.", "sell")
            else:
                with ui.row().classes("w-full flex-wrap gap-3"):
                    for p in lista:
                        tarjeta_publicacion(p, confirmar_borrado)

    def pintar_proximamente(titulo: str):
        contenido.clear()
        with contenido:
            ui.label(titulo).classes("text-2xl font-bold")
            estado_vacio("Próximamente", "Esta sección estará disponible pronto.", "schedule")

    async def pintar():
        seccion = estado["seccion"]
        if seccion == "publicaciones":
            await pintar_publicaciones()
        elif seccion == "bandeja":
            await pintar_bandeja()
        elif seccion in CHIPS:
            pintar_proximamente(CHIPS[seccion])
        else:
            await pintar_resumen()

    async def cambiar(clave: str):
        estado["seccion"] = None if estado["seccion"] == clave else clave
        for k, boton in chips.items():
            activo = k == estado["seccion"]
            boton.props(
                f"color={'primary' if activo else 'grey-3'} "
                f"text-color={'white' if activo else 'black'}"
            )
        await pintar()

    await pintar()

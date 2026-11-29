from nicegui import ui

from components.chat import hora
from components.tarjeta_producto import estado_vacio
from core.api_client import mensaje_error
from core.sesion import cerrar_sesion, token_actual
from core.tema_vender import BARRA, aplicar_tema_vender
from core.validadores_chat import mensaje_valido
from services import mensajes_service as api_m

_ABAJO = "window.scrollTo(0, document.body.scrollHeight)"


@ui.page("/chat/{cid}")
async def pagina_chat(cid: int):
    aplicar_tema_vender()
    token = token_actual()
    if not token:
        return

    codigo, datos = await api_m.conversacion(token, cid)
    if codigo == 401:
        cerrar_sesion()
        return
    if codigo != 200:
        with ui.column().classes("w-full max-w-xl mx-auto p-4 items-center"):
            estado_vacio("Conversación no disponible", "No existe o no tienes acceso.", "chat")
            ui.button("Volver", on_click=lambda: ui.navigate.to("/vender")).props(
                "unelevated no-caps"
            )
        return

    conv = datos.get("conversacion", {})
    estado = {"ultimo": 0}

    with ui.header().classes("shadow-sm items-center flex-nowrap px-2 gap-2").style(BARRA):
        ui.button(icon="arrow_back_ios_new", on_click=lambda: ui.navigate.to("/vender")).props(
            "flat round color=black"
        )
        ui.avatar("person", color="grey-4", text_color="grey-7", size="40px")
        with ui.column().classes("gap-0 min-w-0 grow cursor-pointer").on(
            "click", lambda: ui.navigate.to(f"/anuncio/{int(conv.get('publicacion_id', 0))}")
        ):
            ui.label(str(conv.get("otro", ""))).classes("font-bold leading-tight truncate")
            ui.label(str(conv.get("titulo", ""))).classes("text-xs text-gray-500 truncate")

    contenedor = ui.column().classes("w-full max-w-3xl mx-auto p-4 gap-2 flex-nowrap")

    def pintar(mensajes: list):
        contenedor.clear()
        with contenedor:
            for m in mensajes:
                mio = bool(m.get("mio"))
                with ui.row().classes(
                    "w-full flex-nowrap " + ("justify-end" if mio else "justify-start")
                ):
                    with ui.column().classes(
                        "max-w-[80%] gap-0 rounded-2xl px-3 py-2 "
                        + ("bg-primary text-white" if mio else "bg-gray-200 text-black")
                    ):
                        ui.label(str(m.get("texto", ""))).classes(
                            "whitespace-pre-wrap break-words"
                        )
                        ui.label(hora(m.get("creado_en"))).classes(
                            "text-[10px] opacity-70 self-end"
                        )

    async def refrescar(forzar: bool = False):
        cod, d = await api_m.conversacion(token, cid)
        if cod == 401:
            cerrar_sesion()
            return
        if cod != 200:
            return
        mensajes = d.get("mensajes", [])
        ultimo = mensajes[-1]["id"] if mensajes else 0
        if forzar or ultimo != estado["ultimo"]:
            estado["ultimo"] = ultimo
            pintar(mensajes)
            ui.run_javascript(_ABAJO)

    async def enviar():
        texto = (entrada.value or "").strip()
        if not mensaje_valido(texto):
            ui.notify("Escribe un mensaje (máximo 1000 caracteres, sin < ni >)", type="warning")
            return
        cod = await api_m.enviar(token, cid, texto)
        if cod == 201:
            entrada.value = ""
            await refrescar(True)
        elif cod == 401:
            cerrar_sesion()
        else:
            ui.notify(mensaje_error(cod), type="negative")

    with ui.footer().classes("px-2 py-2").style(BARRA):
        with ui.row().classes("w-full max-w-3xl mx-auto items-center flex-nowrap gap-2"):
            entrada = ui.input(placeholder="Escribe un mensaje").props(
                "outlined rounded dense maxlength=1000"
            ).classes("grow").on("keydown.enter", enviar)
            ui.button(icon="send", on_click=enviar).props("round unelevated")

    mensajes_iniciales = datos.get("mensajes", [])
    estado["ultimo"] = mensajes_iniciales[-1]["id"] if mensajes_iniciales else 0
    pintar(mensajes_iniciales)
    ui.timer(0.3, lambda: ui.run_javascript(_ABAJO), once=True)
    ui.timer(3.0, refrescar)

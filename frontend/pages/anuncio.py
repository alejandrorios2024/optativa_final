import re

from nicegui import ui

from components.chat import hora
from components.tarjeta_producto import estado_vacio
from components.tarjetas_vender import ICONO_TIPO
from core.api_client import mensaje_error
from core.sesion import cerrar_sesion, token_actual
from core.tema_vender import BARRA, aplicar_tema_vender
from core.validadores_chat import mensaje_valido
from services import anuncios_service as api_a
from services import mensajes_service as api_m

_FOTO_RE = re.compile(r"^[0-9a-f]{32}$")
ETIQUETAS = {
    "tipo_vehiculo": "Tipo de vehículo", "anio": "Año", "marca": "Marca",
    "modelo": "Modelo", "propietarios": "Propietarios", "operacion": "Operación",
    "tipo_propiedad": "Tipo de propiedad", "recamaras": "Recámaras",
    "banos": "Baños", "superficie_m2": "Superficie (m²)",
}


def _dinero(valor) -> str:
    try:
        return f"${int(valor):,}"
    except (TypeError, ValueError):
        return "—"


@ui.page("/anuncio/{pub_id}")
async def pagina_anuncio(pub_id: int):
    aplicar_tema_vender()
    token = token_actual()
    if not token:
        return

    with ui.header().classes("shadow-sm items-center flex-nowrap px-2 gap-2").style(BARRA):
        ui.button(icon="arrow_back_ios_new", on_click=lambda: ui.navigate.to("/")).props(
            "flat round color=black"
        )
        ui.label("Publicación").classes("text-lg font-bold")

    codigo, p = await api_a.detalle(token, pub_id)
    if codigo == 401:
        cerrar_sesion()
        return
    if codigo != 200:
        with ui.column().classes("w-full max-w-xl mx-auto p-4 items-center"):
            estado_vacio("Publicación no disponible", "Puede que ya no esté activa.", "search_off")
            ui.button("Volver al catálogo", on_click=lambda: ui.navigate.to("/")).props(
                "unelevated no-caps"
            )
        return

    fotos = [f for f in p.get("fotos", []) if _FOTO_RE.fullmatch(str(f))]

    async def enviar():
        if not mensaje.validate():
            return
        boton.disable()
        try:
            cod, cid = await api_m.iniciar(token, pub_id, mensaje.value.strip())
        finally:
            boton.enable()
        if cod == 201 and cid:
            ui.navigate.to(f"/chat/{int(cid)}")
        elif cod == 401:
            cerrar_sesion()
        else:
            ui.notify(mensaje_error(cod), type="negative")

    with ui.element("div").classes(
        "w-full max-w-5xl mx-auto p-4 flex flex-col md:flex-row gap-6"
    ):
        # ----- Fotos -----
        with ui.column().classes("w-full md:w-3/5 gap-3"):
            if fotos:
                with ui.carousel(animated=True, arrows=True, navigation=True).classes(
                    "w-full rounded-xl"
                ).style("height: clamp(260px, 60vw, 480px)"):
                    for nombre in fotos:
                        with ui.carousel_slide().classes("p-0"):
                            ui.image(f"/media/{nombre}.jpg").props("fit=contain").classes(
                                "w-full h-full"
                            )
            else:
                with ui.element("div").classes(
                    "w-full aspect-video bg-indigo-50 rounded-xl flex items-center justify-center"
                ):
                    ui.icon(ICONO_TIPO.get(p.get("tipo"), "sell"), size="80px").classes(
                        "text-primary"
                    )

        # ----- Información -----
        with ui.column().classes("w-full md:w-2/5 gap-3"):
            ui.label(_dinero(p.get("precio"))).classes("text-3xl font-bold")
            ui.label(str(p.get("titulo", ""))).classes("text-xl leading-snug")
            with ui.row().classes("gap-2"):
                if p.get("categoria"):
                    ui.badge(str(p["categoria"]), color="grey-7")
                if p.get("estado"):
                    ui.badge(str(p["estado"]), color="green")
            ui.label(
                f"Publicado el {hora(p.get('creado_en'))} en "
                f"{p.get('ciudad', '')} · {p.get('codigo_postal', '')}"
            ).classes("text-sm text-gray-500")

            detalles = [
                (ETIQUETAS[k], v) for k, v in (p.get("detalles") or {}).items()
                if k in ETIQUETAS and v not in (None, "")
            ]
            if detalles:
                ui.label("Detalles").classes("text-lg font-bold mt-2")
                for etiqueta, valor in detalles:
                    with ui.row().classes("w-full justify-between flex-nowrap"):
                        ui.label(etiqueta).classes("text-gray-500")
                        ui.label(str(valor)).classes("font-medium text-right")

            if p.get("descripcion"):
                ui.label("Descripción").classes("text-lg font-bold mt-2")
                ui.label(str(p["descripcion"])).classes("whitespace-pre-wrap break-words")

            ui.separator()
            with ui.row().classes("items-center gap-3 flex-nowrap"):
                ui.avatar("person", color="grey-4", text_color="grey-7", size="48px")
                with ui.column().classes("gap-0"):
                    ui.label(str(p.get("vendedor", ""))).classes("font-semibold")
                    ui.label("Vendedor").classes("text-sm text-gray-500")

            if p.get("es_mia"):
                ui.label("Esta es tu publicación.").classes("text-gray-600")
                ui.button(
                    "Ver mis publicaciones", on_click=lambda: ui.navigate.to("/vender")
                ).props("outlined rounded no-caps").classes("w-full")
            else:
                ui.label("Envía un mensaje al vendedor").classes("font-semibold")
                mensaje = ui.textarea(
                    value="¿Sigue disponible?",
                    validation={"Escribe de 1 a 1000 caracteres, sin < ni >": mensaje_valido},
                ).props("outlined rounded autogrow maxlength=1000").classes("w-full")
                boton = ui.button("Enviar mensaje", icon="send", on_click=enviar).props(
                    "unelevated rounded no-caps size=lg"
                ).classes("w-full")

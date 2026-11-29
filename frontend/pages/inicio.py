from nicegui import app, ui

from components.campos import campo_entero, leer_entero
from components.tarjeta_anuncio import tarjeta_anuncio
from components.tarjeta_producto import estado_vacio
from core.ajustes import LIMITE_POR_PAGINA
from core.api_client import mensaje_error, solicitar
from core.catalogos import CATEGORIAS
from core.theme import aplicar_tema
from core.validadores import busqueda_valida
from services import mensajes_service as msg

CATEGORIAS_FILTRO = CATEGORIAS + ["Vehículos", "Propiedades"]


@ui.page("/")
async def pagina_inicio():
    aplicar_tema()
    token = app.storage.user.get("token")
    if not token:
        ui.navigate.to("/login")
        return

    estado = {"pagina": 1, "hay_mas": False}
    _, sin_leer = await msg.resumen(token)

    def salir():
        app.storage.user.clear()
        ui.navigate.to("/login")

    # ---------- Encabezado ----------
    with ui.header().classes(
        "items-center justify-between bg-primary px-6 shadow-md flex-nowrap"
    ):
        with ui.row().classes("items-center gap-2 flex-nowrap"):
            ui.icon("storefront", size="28px")
            ui.label("Marketplace").classes("text-xl font-bold")
        with ui.row().classes("items-center gap-3 flex-nowrap"):
            ui.icon("account_circle", size="24px")
            ui.label(app.storage.user.get("nombre", "")).classes("text-sm gt-xs")
            with ui.button(
                "Mensajes", icon="chat",
                on_click=lambda: ui.navigate.to("/vender?s=bandeja"),
            ).props("flat no-caps color=white"):
                if sin_leer:
                    ui.badge(str(sin_leer), color="red").props("floating")
            ui.button(
                "Vender", icon="sell", on_click=lambda: ui.navigate.to("/vender")
            ).props("flat no-caps color=white")
            ui.button("Salir", icon="logout", on_click=salir).props("flat no-caps color=white")

    # ---------- Lógica ----------
    def pintar(productos, error: bool = False):
        contenedor.clear()
        with contenedor:
            if error:
                estado_vacio(
                    "No se pudo cargar el catálogo",
                    "Intenta de nuevo en unos momentos.",
                    "cloud_off",
                )
            elif not productos:
                estado_vacio(
                    "Aún no hay publicaciones",
                    "Prueba con otros filtros o publica algo con el botón Vender.",
                    "search_off",
                )
            else:
                with ui.element("div").classes(
                    "grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3 w-full"
                ):
                    for p in productos:
                        tarjeta_anuncio(p)

    def actualizar_paginacion():
        pagina_label.text = f"Página {estado['pagina']}"
        btn_anterior.set_enabled(estado["pagina"] > 1)
        btn_siguiente.set_enabled(estado["hay_mas"] and estado["pagina"] < 2000)

    async def buscar(numero: int = 1):
        validos = [busqueda.validate(), pmin.validate(), pmax.validate()]
        if not all(validos):
            return
        minimo, maximo = leer_entero(pmin), leer_entero(pmax)
        if minimo is not None and maximo is not None and minimo > maximo:
            ui.notify("El precio mínimo no puede ser mayor al máximo", type="warning")
            return

        params = {"pagina": numero, "limite": LIMITE_POR_PAGINA}
        if categoria.value in CATEGORIAS_FILTRO:
            params["categoria"] = categoria.value
        texto = (busqueda.value or "").strip()
        if texto:
            params["q"] = texto
        if minimo is not None:
            params["precio_min"] = minimo
        if maximo is not None:
            params["precio_max"] = maximo

        boton_buscar.disable()
        cargando.set_visibility(True)
        try:
            codigo, datos = await solicitar("GET", "/publicaciones", params=params, token=token)
        finally:
            boton_buscar.enable()
            cargando.set_visibility(False)

        if codigo == 401:
            salir()
            return
        if codigo != 200:
            pintar([], error=True)
            ui.notify(mensaje_error(codigo), type="negative")
            return

        productos = datos.get("resultados", [])
        pintar(productos)
        estado["pagina"] = numero
        estado["hay_mas"] = len(productos) >= LIMITE_POR_PAGINA
        actualizar_paginacion()

    async def limpiar():
        busqueda.value = ""
        categoria.value = None
        pmin.value = None
        pmax.value = None
        await buscar(1)

    # ---------- Pantalla ----------
    with ui.column().classes("w-full max-w-6xl mx-auto p-4 gap-4"):
        ui.label("Catálogo de productos").classes("text-2xl font-bold")

        with ui.card().classes("w-full rounded-xl shadow-md"):
            with ui.row().classes("w-full items-start gap-4"):
                busqueda = ui.input(
                    "Buscar producto",
                    validation={"Solo letras, números y espacios (2 a 50)": busqueda_valida},
                ).props("outlined dense clearable maxlength=50").classes("w-64")
                categoria = ui.select(
                    CATEGORIAS_FILTRO, label="Categoría", value=None, clearable=True
                ).props("outlined dense").classes("w-56")
                pmin = campo_entero("Precio mín.").props('prefix="$"')
                pmax = campo_entero("Precio máx.").props('prefix="$"')
                with ui.row().classes("gap-2"):
                    boton_buscar = ui.button(
                        "Buscar", icon="search", on_click=lambda: buscar(1)
                    ).props("unelevated no-caps")
                    ui.button("Limpiar", icon="close", on_click=limpiar).props("flat no-caps")

        cargando = ui.spinner(size="lg").classes("self-center")
        cargando.set_visibility(False)

        contenedor = ui.column().classes("w-full")

        with ui.row().classes("w-full items-center justify-center gap-4"):
            btn_anterior = ui.button(
                "Anterior", on_click=lambda: buscar(max(1, estado["pagina"] - 1))
            ).props("flat no-caps icon=chevron_left")
            pagina_label = ui.label("Página 1").classes("text-gray-600")
            btn_siguiente = ui.button(
                "Siguiente", on_click=lambda: buscar(estado["pagina"] + 1)
            ).props("flat no-caps icon-right=chevron_right")

    actualizar_paginacion()
    await buscar(1)

from nicegui import app, ui

from components.auth_layout import tarjeta_auth
from components.campos import CampoIdentificador, campo_password
from core.theme import aplicar_tema
from services import auth_service


@ui.page("/login")
def pagina_login():
    aplicar_tema()
    if app.storage.user.get("token"):
        ui.navigate.to("/")
        return

    with tarjeta_auth("Bienvenido", "Ingresa a tu cuenta"):
        identificador = CampoIdentificador()
        password = campo_password("Contraseña", estricta=False)

        async def ingresar():
            id_ok = identificador.es_valido()
            pw_ok = password.validate()
            if not (id_ok and pw_ok):
                return
            boton.disable()
            try:
                ok, resultado = await auth_service.iniciar_sesion(
                    identificador.valor(), password.value
                )
            finally:
                boton.enable()
            if ok:
                app.storage.user["token"] = resultado["access_token"]
                app.storage.user["nombre"] = str(resultado.get("nombre", ""))[:80]
                ui.navigate.to("/")
            else:
                password.value = ""
                ui.notify(resultado, type="negative")

        boton = ui.button("Ingresar", on_click=ingresar).props(
            "unelevated no-caps size=lg"
        ).classes("w-full")

        with ui.row().classes("w-full justify-center gap-1"):
            ui.label("¿Aún no tienes cuenta?").classes("text-gray-500")
            ui.link("Haz clic aquí para crear una", "/registro")

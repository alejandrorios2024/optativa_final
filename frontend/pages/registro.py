from nicegui import app, ui

from components.auth_layout import tarjeta_auth
from components.campos import CampoIdentificador, campo_password
from core.theme import aplicar_tema
from core.validadores import nombre_valido
from services import auth_service


@ui.page("/registro")
def pagina_registro():
    aplicar_tema()
    if app.storage.user.get("token"):
        ui.navigate.to("/")
        return

    with tarjeta_auth("Crear cuenta", "Regístrate con tu correo o teléfono"):
        nombre = ui.input(
            "Nombre completo",
            validation={"Solo letras y espacios (3 a 80)": nombre_valido},
        ).props("outlined dense maxlength=80").classes("w-full")

        identificador = CampoIdentificador()
        password = campo_password("Contraseña")
        confirmar = ui.input(
            "Confirmar contraseña",
            password=True,
            password_toggle_button=True,
            validation={"Las contraseñas no coinciden": lambda v: v == password.value},
        ).props("outlined dense maxlength=128").classes("w-full")

        terminos = ui.checkbox("Acepto los términos y condiciones")

        async def crear_cuenta():
            validos = [
                nombre.validate(),
                identificador.es_valido(),
                password.validate(),
                confirmar.validate(),
            ]
            if not all(validos):
                return
            if not terminos.value:
                ui.notify("Debes aceptar los términos", type="warning")
                return
            boton.disable()
            try:
                ok, mensaje = await auth_service.registrar(
                    nombre.value.strip(), identificador.valor(), password.value
                )
            finally:
                boton.enable()
            if ok:
                ui.notify(mensaje, type="positive")
                ui.navigate.to("/login")
            else:
                ui.notify(mensaje, type="negative")

        boton = ui.button("Crear cuenta", on_click=crear_cuenta).props(
            "unelevated no-caps size=lg"
        ).classes("w-full")

        with ui.row().classes("w-full justify-center gap-1"):
            ui.label("¿Ya tienes cuenta?").classes("text-gray-500")
            ui.link("Ingresa aquí", "/login")

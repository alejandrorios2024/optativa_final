from nicegui import app, ui


def token_actual():
    token = app.storage.user.get("token")
    if not token:
        ui.navigate.to("/login")
    return token


def nombre_actual() -> str:
    return str(app.storage.user.get("nombre", ""))


def cerrar_sesion():
    app.storage.user.clear()
    ui.navigate.to("/login")

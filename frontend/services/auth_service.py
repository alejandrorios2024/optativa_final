from core.api_client import mensaje_error, solicitar


async def registrar(nombre: str, identificador: str, password: str):
    estado, _ = await solicitar(
        "POST",
        "/auth/registro",
        json={"nombre": nombre, "identificador": identificador, "password": password},
    )
    if estado == 201:
        return True, "Cuenta creada, ya puedes ingresar"
    return False, mensaje_error(estado)


async def iniciar_sesion(identificador: str, password: str):
    estado, datos = await solicitar(
        "POST",
        "/auth/login",
        json={"identificador": identificador, "password": password},
    )
    if estado == 200 and "access_token" in datos:
        return True, datos
    return False, mensaje_error(estado)

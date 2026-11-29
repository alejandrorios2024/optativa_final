import re

from nicegui import ui

from core.validadores import correo_valido, password_valida, telefono_valido


class CampoIdentificador:
    """Selector Correo / Teléfono. El teléfono solo admite 10 dígitos."""

    def __init__(self):
        self.modo = ui.toggle(
            {"correo": "Correo", "telefono": "Teléfono"}, value="correo"
        ).props("spread no-caps unelevated").classes("w-full")

        self.correo = ui.input(
            "Correo electrónico",
            placeholder="tucorreo@gmail.com",
            validation={"Ingresa un correo válido": correo_valido},
        ).props("outlined dense maxlength=254 inputmode=email").classes("w-full")

        self.telefono = ui.input(
            "Teléfono",
            placeholder="10 dígitos",
            validation={"Ingresa exactamente 10 dígitos": telefono_valido},
        ).props(
            'outlined dense prefix="+52" mask="##########" unmasked-value inputmode=numeric'
        ).classes("w-full")

        self.correo.bind_visibility_from(self.modo, "value", lambda v: v == "correo")
        self.telefono.bind_visibility_from(self.modo, "value", lambda v: v == "telefono")

    def _activo(self):
        return self.correo if self.modo.value == "correo" else self.telefono

    def valor(self) -> str:
        v = (self._activo().value or "").strip()
        if self.modo.value == "correo":
            return v.lower()
        return "+52" + re.sub(r"\D", "", v, flags=re.ASCII)

    def es_valido(self) -> bool:
        return self._activo().validate()


def campo_password(label: str = "Contraseña", estricta: bool = True):
    if estricta:
        validacion = {"8 a 128 caracteres, con letras y números": password_valida}
    else:
        validacion = {"Escribe tu contraseña": lambda v: 1 <= len(v or "") <= 128}
    return ui.input(
        label,
        password=True,
        password_toggle_button=True,
        validation=validacion,
    ).props("outlined dense maxlength=128").classes("w-full")


def campo_entero(label: str, minimo: int = 0, maximo: int = 1_000_000):
    """Campo que solo acepta enteros: bloquea e, +, -, punto y coma al teclear."""
    campo = ui.number(
        label,
        value=None,
        min=minimo,
        max=maximo,
        step=1,
        precision=0,
        validation={
            f"Entero entre {minimo} y {maximo}": lambda v: v is None
            or (float(v).is_integer() and minimo <= v <= maximo)
        },
    ).props("outlined dense inputmode=numeric").classes("w-40")
    campo.on(
        "keydown",
        js_handler="(e) => { if (['e','E','+','-','.',','].includes(e.key)) e.preventDefault(); }",
    )
    return campo


def leer_entero(campo):
    """Devuelve int o None; nunca un valor fuera del dominio."""
    v = campo.value
    if v is None or v == "":
        return None
    try:
        n = float(v)
    except (TypeError, ValueError):
        return None
    return int(n) if n.is_integer() else None

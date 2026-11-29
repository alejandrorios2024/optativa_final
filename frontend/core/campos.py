import re
from nicegui import ui

EMAIL_RE = re.compile(r"^[\w.+-]+@[\w-]+\.[\w.-]+$")


def _correo_valido(v: str) -> bool:
    return bool(EMAIL_RE.match(v or ""))


def _telefono_valido(v: str) -> bool:
    return bool(re.fullmatch(r"\d{10}", v or ""))


class CampoIdentificador:
    """Selector Correo / Teléfono con sus validaciones."""

    def __init__(self):
        self.modo = ui.toggle(
            {"correo": "Correo", "telefono": "Teléfono"}, value="correo"
        ).props("spread no-caps unelevated").classes("w-full")

        self.correo = ui.input(
            "Correo electrónico",
            placeholder="tucorreo@gmail.com",
            validation={"Ingresa un correo válido": _correo_valido},
        ).props("outlined dense").classes("w-full")

        self.telefono = ui.input(
            "Teléfono",
            placeholder="10 dígitos",
            validation={"Ingresa 10 dígitos": _telefono_valido},
        ).props('outlined dense prefix="+52"').classes("w-full")

        self.correo.bind_visibility_from(self.modo, "value", lambda v: v == "correo")
        self.telefono.bind_visibility_from(self.modo, "value", lambda v: v == "telefono")

    def _activo(self):
        return self.correo if self.modo.value == "correo" else self.telefono

    def valor(self) -> str:
        v = self._activo().value.strip()
        return v.lower() if self.modo.value == "correo" else f"+52{v}"

    def es_valido(self) -> bool:
        return self._activo().validate()


def campo_password(label: str = "Contraseña", minimo: int = 8):
    return ui.input(
        label,
        password=True,
        password_toggle_button=True,
        validation={f"Mínimo {minimo} caracteres": lambda v: len(v or "") >= minimo},
    ).props("outlined dense").classes("w-full")
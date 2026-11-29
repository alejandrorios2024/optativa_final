from nicegui import ui

from core.catalogos import UBICACION_DEFECTO
from core.validadores_pub import (
    ciudad_valida,
    cp_valido,
    descripcion_valida,
)

_BASE = "outlined rounded"
_JS_SOLO_ENTEROS = (
    "(e) => { if (['e','E','+','-','.',','].includes(e.key)) e.preventDefault(); }"
)


def campo_texto(label, validador, mensaje, maximo=100):
    return ui.input(label, validation={mensaje: validador}).props(
        f"{_BASE} maxlength={maximo}"
    ).classes("w-full")


def campo_descripcion(label="Descripción", ayuda="Opcional", maximo=1000):
    return ui.textarea(
        label,
        validation={"Máximo 1000 caracteres, sin < ni >": descripcion_valida},
    ).props(f'{_BASE} autogrow maxlength={maximo} hint="{ayuda}"').classes("w-full")


def campo_entero_pub(label, minimo, maximo, requerido=True, prefijo=None):
    """Solo enteros: bloquea e, +, -, punto y coma al teclear."""

    def valido(v):
        if v is None or v == "":
            return not requerido
        try:
            n = float(v)
        except (TypeError, ValueError):
            return False
        return n.is_integer() and minimo <= n <= maximo

    props = f"{_BASE} inputmode=numeric"
    if prefijo:
        props += f' prefix="{prefijo}"'
    campo = ui.number(
        label, value=None, min=minimo, max=maximo, step=1, precision=0,
        validation={f"Entero entre {minimo:,} y {maximo:,}": valido},
    ).props(props).classes("w-full")
    campo.on("keydown", js_handler=_JS_SOLO_ENTEROS)
    return campo


def campo_seleccion(label, opciones, requerido=True, ayuda=None):
    validacion = {"Selecciona una opción": lambda v: v is not None} if requerido else None
    props = _BASE + (f' hint="{ayuda}"' if ayuda else "") + ("" if requerido else " clearable")
    return ui.select(opciones, label=label, value=None, validation=validacion).props(
        props
    ).classes("w-full")


class Ubicacion:
    """Ciudad y código postal editables. estilo: 'linea' o 'campo'."""

    def __init__(self, estilo: str = "linea"):
        self.ciudad, self.cp = UBICACION_DEFECTO
        self._etiquetas: list = []

        with ui.dialog() as self.dialogo, ui.card().classes("w-full max-w-sm gap-3"):
            ui.label("Editar ubicación").classes("text-lg font-bold")
            self._in_ciudad = ui.input(
                "Ciudad", value=self.ciudad,
                validation={"Solo letras (2 a 60)": ciudad_valida},
            ).props(f"{_BASE} maxlength=60").classes("w-full")
            self._in_cp = ui.input(
                "Código postal", value=self.cp,
                validation={"Ingresa 5 dígitos": cp_valido},
            ).props(
                f'{_BASE} maxlength=5 mask="#####" unmasked-value inputmode=numeric'
            ).classes("w-full")
            with ui.row().classes("w-full justify-end gap-2"):
                ui.button("Cancelar", on_click=self.dialogo.close).props("flat no-caps")
                ui.button("Guardar", on_click=self._guardar).props("unelevated no-caps")

        if estilo == "linea":
            ui.label("Ubicación").classes("text-xl font-bold")
            with ui.row().classes("items-center gap-1"):
                self._etiquetas.append(ui.label(self.texto).classes("text-lg text-gray-600"))
                ui.button("Editar", on_click=self.dialogo.open).props(
                    "flat dense no-caps color=primary"
                ).classes("text-lg")
        else:
            with ui.card().props("flat bordered").classes(
                "w-full cursor-pointer rounded-3xl px-4 py-2"
            ).on("click", self.dialogo.open):
                with ui.row().classes("w-full items-center justify-between flex-nowrap"):
                    with ui.column().classes("gap-0"):
                        ui.label("Ubicación").classes("text-sm text-gray-500")
                        self._etiquetas.append(ui.label(self.texto).classes("text-lg"))
                    ui.icon("arrow_drop_down", size="28px").classes("text-gray-600")

    @property
    def texto(self) -> str:
        return f"{self.ciudad} · {self.cp}"

    def _guardar(self):
        if not (self._in_ciudad.validate() and self._in_cp.validate()):
            return
        self.ciudad = self._in_ciudad.value.strip()
        self.cp = self._in_cp.value
        for etiqueta in self._etiquetas:
            etiqueta.text = self.texto
        self.dialogo.close()

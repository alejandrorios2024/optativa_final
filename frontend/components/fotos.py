import base64
import inspect
from io import BytesIO

from nicegui import ui
from PIL import Image

MAX_BYTES = 5 * 1024 * 1024
_FORMATOS = {"JPEG", "PNG", "WEBP"}


def _validar_imagen(datos: bytes):
    """Abre la imagen de verdad (no confía en la extensión). Devuelve (mime, miniatura)."""
    try:
        with Image.open(BytesIO(datos)) as img:
            if img.format not in _FORMATOS:
                return None
            mime = Image.MIME[img.format]
            img.load()
            mini = img.convert("RGB")
            mini.thumbnail((240, 240))
            salida = BytesIO()
            mini.save(salida, "JPEG", quality=80)
            return mime, salida.getvalue()
    except Exception:
        return None


async def _leer(e):
    archivo = getattr(e, "file", None)
    if archivo is not None:  # NiceGUI 3.x o superior
        datos = archivo.read()
        return await datos if inspect.isawaitable(datos) else datos
    return e.content.read()  # NiceGUI 2.x


class SelectorFotos:
    """Elegir y previsualizar fotos; se suben al publicar."""

    def __init__(self, maximo: int, ayuda: str, con_guia: bool = False):
        self.maximo = maximo
        self.ayuda = ayuda
        self.fotos: list[tuple[str, bytes, bytes]] = []  # (mime, original, miniatura)

        self._uploader = ui.upload(
            on_upload=self._al_subir,
            on_rejected=lambda: ui.notify("Archivo rechazado (máximo 5 MB)", type="warning"),
            multiple=True, auto_upload=True, max_file_size=MAX_BYTES,
        ).props('accept="image/jpeg,image/png,image/webp"').classes("hidden")

        # Se ejecuta en el navegador, dentro del clic del usuario (necesario en Safari).
        id_ = self._uploader.id
        abrir = (
            "() => {"
            f" const el = getElement({id_});"
            " const q = el && el.$refs && el.$refs.qRef;"
            " if (q && q.pickFiles) { q.pickFiles(); return; }"
            f" const i = document.querySelector('#c{id_} input[type=file]');"
            " if (i) i.click();"
            " }"
        )

        with ui.column().classes("w-full items-center gap-2 cursor-pointer").on(
            "click", js_handler=abrir
        ):
            ui.button(icon="add_photo_alternate").props(
                "round unelevated color=grey-3 text-color=black size=xl"
            )
            ui.label("Agregar fotos").classes("text-base")

        self._galeria = ui.row().classes("w-full flex-wrap gap-2 justify-center")
        self._contador = ui.label().classes("text-sm text-gray-500")
        if con_guia:
            ui.button(
                "Cómo tomar una buena foto de tu artículo", on_click=self._guia
            ).props("flat dense no-caps color=primary").classes("self-start")
        self._pintar()

    async def _al_subir(self, e):
        contenido = await _leer(e)
        if len(self.fotos) >= self.maximo:
            ui.notify(f"Máximo {self.maximo} fotos", type="warning")
            return
        if len(contenido) > MAX_BYTES:
            ui.notify("La foto pesa más de 5 MB", type="warning")
            return
        resultado = _validar_imagen(contenido)
        if resultado is None:
            ui.notify("Solo se permiten imágenes JPG, PNG o WEBP válidas", type="negative")
            return
        mime, miniatura = resultado
        self.fotos.append((mime, contenido, miniatura))
        self._pintar()

    def _quitar(self, indice: int):
        if 0 <= indice < len(self.fotos):
            self.fotos.pop(indice)
            self._pintar()

    def _pintar(self):
        self._galeria.clear()
        with self._galeria:
            for i, (_, _, miniatura) in enumerate(self.fotos):
                origen = "data:image/jpeg;base64," + base64.b64encode(miniatura).decode()
                with ui.element("div").classes("relative w-24 h-24 shrink-0"):
                    ui.image(origen).props("fit=cover").classes("w-24 h-24 rounded-xl")
                    ui.button(icon="close", on_click=lambda i=i: self._quitar(i)).props(
                        "round dense size=xs color=grey-8"
                    ).classes("absolute top-1 right-1")
                    if i == 0:
                        ui.badge("Principal").classes("absolute bottom-1 left-1")
        self._contador.text = f"Fotos: {len(self.fotos)}/{self.maximo} · {self.ayuda}"

    def _guia(self):
        with ui.dialog() as d, ui.card().classes("w-full max-w-md gap-2"):
            ui.label("Cómo tomar una buena foto").classes("text-lg font-bold")
            for consejo in (
                "Usa luz natural y evita sombras fuertes.",
                "Fondo limpio y sin objetos que distraigan.",
                "Toma el artículo completo y algunos detalles.",
                "Mantén la cámara quieta para que no salga borrosa.",
            ):
                ui.label(f"• {consejo}").classes("text-gray-700")
            ui.button("Entendido", on_click=d.close).props("unelevated no-caps")
        d.open()

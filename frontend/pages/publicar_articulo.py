from nicegui import ui

from components.campos import leer_entero
from components.campos_publicacion import (
    Ubicacion,
    campo_descripcion,
    campo_entero_pub,
    campo_seleccion,
    campo_texto,
)
from components.fotos import SelectorFotos
from components.pantalla_formulario import (
    aviso_legal,
    interruptor_respuesta,
    pantalla_formulario,
    resultado_creacion,
)
from core.catalogos import CATEGORIAS, ESTADOS_ARTICULO, MAX_FOTOS_ARTICULO
from core.sesion import token_actual
from core.tema_vender import aplicar_tema_vender
from core.validadores_pub import titulo_valido
from services import publicaciones_service as api


@ui.page("/publicar/articulo")
async def pagina_articulo():
    aplicar_tema_vender()
    token = token_actual()
    if not token:
        return

    async def publicar():
        validos = [
            titulo.validate(), precio.validate(), categoria.validate(),
            estado.validate(), descripcion.validate(),
        ]
        if not all(validos):
            ui.notify("Revisa los campos marcados", type="warning")
            return
        boton.disable()
        try:
            codigo = await api.crear_con_fotos(token, fotos.fotos, {
                "tipo": "articulo",
                "titulo": titulo.value.strip(),
                "precio": leer_entero(precio),
                "categoria": categoria.value,
                "estado": estado.value,
                "descripcion": (descripcion.value or "").strip() or None,
                "ciudad": ubicacion.ciudad,
                "codigo_postal": ubicacion.cp,
                "respuesta_automatica": bool(auto.value),
            })
        finally:
            boton.enable()
        resultado_creacion(codigo)

    with pantalla_formulario("Nueva publicación", "Publicar", publicar):
        fotos = SelectorFotos(
            MAX_FOTOS_ARTICULO,
            "Elige primero la foto principal de la publicación.",
            con_guia=True,
        )
        titulo = campo_texto("Título", titulo_valido, "3 a 100 caracteres, sin símbolos raros")
        precio = campo_entero_pub("Precio", 0, 100_000_000, prefijo="$")
        categoria = campo_seleccion("Categoría", CATEGORIAS)
        estado = campo_seleccion("Estado", ESTADOS_ARTICULO)
        descripcion = campo_descripcion()
        ubicacion = Ubicacion("linea")
        auto = interruptor_respuesta()
        aviso_legal()
        boton = ui.button("Publicar", on_click=publicar).props(
            "unelevated rounded no-caps size=lg"
        ).classes("w-full")

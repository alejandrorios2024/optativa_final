from nicegui import ui

from components.campos import leer_entero
from components.campos_publicacion import (
    Ubicacion,
    campo_descripcion,
    campo_entero_pub,
    campo_seleccion,
)
from components.fotos import SelectorFotos
from components.pantalla_formulario import (
    aviso_legal,
    interruptor_respuesta,
    pantalla_formulario,
    resultado_creacion,
)
from core.catalogos import MAX_FOTOS_VEHICULO, OPERACIONES, TIPOS_PROPIEDAD
from core.sesion import token_actual
from core.tema_vender import aplicar_tema_vender
from services import publicaciones_service as api


@ui.page("/publicar/propiedad")
async def pagina_propiedad():
    aplicar_tema_vender()
    token = token_actual()
    if not token:
        return

    async def publicar():
        validos = [
            operacion.validate(), tipo.validate(), recamaras.validate(),
            banos.validate(), superficie.validate(), precio.validate(),
            descripcion.validate(),
        ]
        if not all(validos):
            ui.notify("Revisa los campos marcados", type="warning")
            return
        boton.disable()
        try:
            codigo = await api.crear_con_fotos(token, fotos.fotos, {
                "tipo": "propiedad",
                "operacion": operacion.value,
                "tipo_propiedad": tipo.value,
                "recamaras": leer_entero(recamaras),
                "banos": leer_entero(banos),
                "superficie_m2": leer_entero(superficie),
                "precio": leer_entero(precio),
                "descripcion": (descripcion.value or "").strip() or None,
                "ciudad": ubicacion.ciudad,
                "codigo_postal": ubicacion.cp,
                "respuesta_automatica": bool(auto.value),
            })
        finally:
            boton.enable()
        resultado_creacion(codigo)

    with pantalla_formulario("Nueva publicación de propiedad", "Publicar", publicar):
        fotos = SelectorFotos(
            MAX_FOTOS_VEHICULO,
            "Elige la foto principal y agrega imágenes adicionales de la propiedad.",
        )
        operacion = campo_seleccion("Venta o alquiler", OPERACIONES)
        tipo = campo_seleccion("Tipo de propiedad", TIPOS_PROPIEDAD)
        recamaras = campo_entero_pub("Recámaras", 0, 20)
        banos = campo_entero_pub("Baños", 0, 20)
        superficie = campo_entero_pub("Superficie (m²)", 1, 100_000)
        ubicacion = Ubicacion("campo")
        precio = campo_entero_pub("Precio", 0, 100_000_000, prefijo="$")
        descripcion = campo_descripcion()
        auto = interruptor_respuesta()
        aviso_legal()
        boton = ui.button("Publicar", on_click=publicar).props(
            "unelevated rounded no-caps size=lg"
        ).classes("w-full")

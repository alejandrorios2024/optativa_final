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
    abrir_confirmacion,
    aviso_legal,
    interruptor_respuesta,
    pantalla_formulario,
    resultado_creacion,
)
from core.catalogos import ANIOS, MAX_FOTOS_VEHICULO, PROPIETARIOS, TIPOS_VEHICULO
from core.sesion import token_actual
from core.tema_vender import aplicar_tema_vender
from core.validadores_pub import texto_valido
from services import publicaciones_service as api


@ui.page("/publicar/vehiculo")
async def pagina_vehiculo():
    aplicar_tema_vender()
    token = token_actual()
    if not token:
        return

    async def siguiente():
        validos = [
            tipo.validate(), anio.validate(), marca.validate(), modelo.validate(),
            precio.validate(), descripcion.validate(),
        ]
        if not all(validos):
            ui.notify("Revisa los campos marcados", type="warning")
            return
        datos = {
            "tipo": "vehiculo",
            "tipo_vehiculo": tipo.value,
            "anio": int(anio.value),
            "marca": marca.value.strip(),
            "modelo": modelo.value.strip(),
            "propietarios": propietarios.value,
            "precio": leer_entero(precio),
            "descripcion": (descripcion.value or "").strip() or None,
            "ciudad": ubicacion.ciudad,
            "codigo_postal": ubicacion.cp,
            "respuesta_automatica": bool(auto.value),
        }

        async def confirmar():
            resultado_creacion(await api.crear_con_fotos(token, fotos.fotos, datos))

        abrir_confirmacion(
            f"{datos['marca']} {datos['modelo']} {datos['anio']}",
            [
                f"Tipo: {datos['tipo_vehiculo']}",
                f"Precio: ${datos['precio']:,}",
                f"Ubicación: {datos['ciudad']} · {datos['codigo_postal']}",
            ],
            confirmar,
        )

    with pantalla_formulario("Nueva publicación de vehículo", "Siguiente", siguiente):
        fotos = SelectorFotos(
            MAX_FOTOS_VEHICULO,
            "Elige la foto principal y agrega imágenes adicionales para mostrar "
            "mejor el vehículo que ofreces.",
        )
        tipo = campo_seleccion("Tipo de vehículo", TIPOS_VEHICULO)
        anio = campo_seleccion("Año", ANIOS)
        marca = campo_texto("Marca", texto_valido, "Solo letras y números (1 a 40)", 40)
        modelo = campo_texto("Modelo", texto_valido, "Solo letras y números (1 a 40)", 40)
        propietarios = campo_seleccion(
            "Número de propietarios", PROPIETARIOS, requerido=False, ayuda="Opcional"
        )
        ubicacion = Ubicacion("campo")
        precio = campo_entero_pub("Precio", 0, 100_000_000, prefijo="$")
        descripcion = campo_descripcion(
            ayuda="Incluye detalles, como daños, la garantía y cualquier accidente anterior."
        )
        auto = interruptor_respuesta()
        aviso_legal()
        ui.button("Siguiente", on_click=siguiente).props(
            "unelevated rounded no-caps size=lg"
        ).classes("w-full")

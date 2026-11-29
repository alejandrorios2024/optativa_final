from nicegui import ui

ICONOS = {
    "Electrónica": "devices",
    "Electrodomésticos": "blender",
    "Ropa y Accesorios": "checkroom",
    "Hogar": "chair",
    "Deportes": "sports_soccer",
    "Juguetes": "toys",
    "Libros": "menu_book",
    "Belleza y Salud": "spa",
}


def _precio(valor) -> str:
    try:
        return f"${float(valor):,.2f}"
    except (TypeError, ValueError):
        return "—"


def _stock(valor) -> int:
    try:
        return max(0, int(valor))
    except (TypeError, ValueError):
        return 0


def tarjeta_producto(p: dict):
    """Muestra los datos como texto (ui.label), nunca como HTML."""
    categoria = str(p.get("category", ""))
    stock = _stock(p.get("stock"))

    with ui.card().classes(
        "w-full gap-2 rounded-xl shadow-md hover:shadow-xl transition-shadow"
    ):
        with ui.row().classes("w-full items-center justify-center bg-indigo-50 rounded-lg py-6"):
            ui.icon(ICONOS.get(categoria, "inventory_2"), size="48px").classes("text-primary")

        ui.label(categoria).classes("text-xs uppercase tracking-wide text-gray-500")
        ui.label(str(p.get("name", ""))).classes(
            "text-base font-semibold leading-snug line-clamp-2 min-h-[2.75rem]"
        )
        ui.label(_precio(p.get("price"))).classes("text-2xl font-bold text-primary")

        with ui.row().classes("w-full items-center justify-between no-wrap"):
            if stock > 0:
                ui.badge(f"{stock} disponibles", color="green")
            else:
                ui.badge("Agotado", color="red")
            ui.label(str(p.get("seller", ""))).classes("text-xs text-gray-500 truncate")


def estado_vacio(
    titulo: str = "No se encontraron productos",
    detalle: str = "Prueba con otros filtros.",
    icono: str = "search_off",
):
    with ui.column().classes("w-full items-center py-16 gap-2"):
        ui.icon(icono, size="64px").classes("text-gray-400")
        ui.label(titulo).classes("text-lg font-medium text-gray-600")
        ui.label(detalle).classes("text-sm text-gray-400")

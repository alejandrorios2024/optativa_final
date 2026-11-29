from nicegui import ui

PRIMARY = "#4F46E5"


def aplicar_tema():
    ui.colors(primary=PRIMARY, secondary="#0EA5E9", accent="#F59E0B")
    ui.query("body").style(
        "background: linear-gradient(135deg, #eef2ff 0%, #f0f9ff 100%)"
    )

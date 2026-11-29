from nicegui import ui

from core.theme import aplicar_tema

AZUL = "#0866FF"
BARRA = "background:#ffffff !important; color:#000000 !important"


def aplicar_tema_vender():
    aplicar_tema()
    ui.colors(primary=AZUL)
    ui.query("body").style("background: #ffffff")

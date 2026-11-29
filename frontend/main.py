import os

from nicegui import app, ui

from core.seguridad import ES_PROD, CabecerasSeguras, obtener_secreto

import pages.inicio              # noqa: F401
import pages.login               # noqa: F401
import pages.registro            # noqa: F401
import pages.vender              # noqa: F401
import pages.anuncio             # noqa: F401
import pages.chat                # noqa: F401
import pages.publicar_articulo   # noqa: F401
import pages.publicar_vehiculo   # noqa: F401
import pages.publicar_propiedad  # noqa: F401
import pages.media               # noqa: F401

app.add_middleware(CabecerasSeguras)

ui.run(
    title="Marketplace",
    favicon="🛒",
    host=os.getenv("HOST", "127.0.0.1"),
    port=int(os.getenv("PORT", 3000)),
    storage_secret=obtener_secreto(),
    reload=not ES_PROD,
    show=not ES_PROD,
)

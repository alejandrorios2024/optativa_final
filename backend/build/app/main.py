import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from mangum import Mangum

from app.config import ES_PROD
from app.routers import auth, mensajes, products, publicaciones

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("marketplace")

app = FastAPI(
    title="Marketplace",
    docs_url=None if ES_PROD else "/docs",
    redoc_url=None,
    openapi_url=None if ES_PROD else "/openapi.json",
)

# Sin CORS: el navegador no llama a esta API; lo hace el servidor del frontend.


@app.middleware("http")
async def cabeceras_seguras(request: Request, call_next):
    respuesta = await call_next(request)
    respuesta.headers["X-Content-Type-Options"] = "nosniff"
    respuesta.headers["X-Frame-Options"] = "DENY"
    respuesta.headers["Referrer-Policy"] = "no-referrer"
    respuesta.headers.setdefault("Cache-Control", "no-store")
    respuesta.headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains"
    return respuesta


@app.exception_handler(RequestValidationError)
async def validacion(request: Request, exc: RequestValidationError):
    log.warning(
        "422 en %s %s: %s", request.method, request.url.path,
        [(".".join(str(x) for x in e["loc"]), e["type"]) for e in exc.errors()],
    )
    return JSONResponse(status_code=422, content={"detail": "Datos no válidos"})


@app.exception_handler(Exception)
async def error_general(request: Request, exc: Exception):
    log.exception("Error no controlado en %s", request.url.path)  # solo a CloudWatch
    return JSONResponse(status_code=500, content={"detail": "Error interno"})


@app.get("/salud")
def salud():
    return {"ok": True}


app.include_router(auth.router)
app.include_router(products.router)
app.include_router(publicaciones.router)
app.include_router(mensajes.router)

handler = Mangum(app, lifespan="off")

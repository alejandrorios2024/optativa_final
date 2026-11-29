import datetime as dt
import re
from typing import Annotated, Literal, Optional, Union

from pydantic import Field, field_validator, model_validator

from app.schemas import Categoria, Estricto

TITULO_RE = re.compile(r"^[A-Za-z0-9ÁÉÍÓÚÜÑáéíóúüñ .,'+&()/#%-]{3,100}$")
TEXTO_RE = re.compile(r"^[A-Za-z0-9ÁÉÍÓÚÜÑáéíóúüñ .'&/-]{1,40}$")
CIUDAD_RE = re.compile(r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ .'-]{2,60}$")
CP_RE = re.compile(r"^\d{5}$", re.ASCII)
FOTO_RE = re.compile(r"^[0-9a-f]{32}$")
PROHIBIDOS = re.compile(r"[<>\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")

EstadoArticulo = Literal[
    "Nuevo", "Usado - Como nuevo", "Usado - Buen estado", "Usado - Aceptable"
]
TipoVehiculo = Literal["Auto", "Camioneta", "Motocicleta", "Camión", "Otro"]
TipoPropiedad = Literal["Casa", "Departamento", "Terreno", "Local comercial", "Oficina"]
Operacion = Literal["Venta", "Alquiler"]


class Base(Estricto):
    # strict=True: solo enteros reales (rechaza "12", 12.5 y true)
    precio: int = Field(strict=True, ge=0, le=100_000_000)
    ciudad: str
    codigo_postal: str
    descripcion: Optional[str] = Field(None, max_length=1000)
    respuesta_automatica: bool = False
    fotos: list[str] = Field(default_factory=list, max_length=20)

    @field_validator("fotos")
    @classmethod
    def _fotos(cls, v):
        if len(set(v)) != len(v) or not all(FOTO_RE.fullmatch(x) for x in v):
            raise ValueError("Fotos no válidas")
        return v

    @field_validator("ciudad")
    @classmethod
    def _ciudad(cls, v):
        if not CIUDAD_RE.fullmatch(v):
            raise ValueError("Ciudad no válida")
        return v

    @field_validator("codigo_postal")
    @classmethod
    def _cp(cls, v):
        if not CP_RE.fullmatch(v):
            raise ValueError("Código postal no válido")
        return v

    @field_validator("descripcion")
    @classmethod
    def _descripcion(cls, v):
        if v is None:
            return None
        v = v.strip()
        if PROHIBIDOS.search(v):
            raise ValueError("Descripción no válida")
        return v or None


class Articulo(Base):
    tipo: Literal["articulo"]
    titulo: str = Field(max_length=100)
    categoria: Categoria
    estado: EstadoArticulo

    @field_validator("titulo")
    @classmethod
    def _titulo(cls, v):
        if not TITULO_RE.fullmatch(v):
            raise ValueError("Título no válido")
        return v

    @model_validator(mode="after")
    def _max_fotos(self):
        if len(self.fotos) > 10:
            raise ValueError("Máximo 10 fotos")
        return self


class Vehiculo(Base):
    tipo: Literal["vehiculo"]
    tipo_vehiculo: TipoVehiculo
    anio: int = Field(strict=True, ge=1950, le=2100)
    marca: str = Field(max_length=40)
    modelo: str = Field(max_length=40)
    propietarios: Optional[int] = Field(None, strict=True, ge=1, le=10)

    @field_validator("marca", "modelo")
    @classmethod
    def _texto(cls, v):
        if not TEXTO_RE.fullmatch(v):
            raise ValueError("Texto no válido")
        return v

    @field_validator("anio")
    @classmethod
    def _anio(cls, v):
        if v > dt.date.today().year + 1:
            raise ValueError("Año no válido")
        return v


class Propiedad(Base):
    tipo: Literal["propiedad"]
    operacion: Operacion
    tipo_propiedad: TipoPropiedad
    recamaras: int = Field(strict=True, ge=0, le=20)
    banos: int = Field(strict=True, ge=0, le=20)
    superficie_m2: int = Field(strict=True, ge=1, le=100_000)


PublicacionIn = Annotated[
    Union[Articulo, Vehiculo, Propiedad], Field(discriminator="tipo")
]


# ---------- Catálogo público ----------
from app.schemas import BUSQUEDA_RE  # noqa: E402

CategoriaCatalogo = Literal[
    "Electrónica", "Electrodomésticos", "Ropa y Accesorios", "Hogar",
    "Deportes", "Juguetes", "Libros", "Belleza y Salud",
    "Vehículos", "Propiedades",
]
_ENTERO_RE = re.compile(r"^\d{1,9}$", re.ASCII)


class FiltrosCatalogo(Estricto):
    categoria: Optional[CategoriaCatalogo] = None
    q: Optional[str] = None
    precio_min: Optional[int] = Field(None, ge=0, le=100_000_000)
    precio_max: Optional[int] = Field(None, ge=0, le=100_000_000)
    pagina: int = Field(1, ge=1, le=2000)
    limite: int = Field(20, ge=1, le=100)

    @field_validator("precio_min", "precio_max", "pagina", "limite", mode="before")
    @classmethod
    def _solo_enteros(cls, v):
        if v is None:
            return v
        if isinstance(v, bool):
            raise ValueError("Debe ser un entero")
        if isinstance(v, int):
            return v
        if isinstance(v, str) and _ENTERO_RE.fullmatch(v):
            return int(v)
        raise ValueError("Debe ser un entero")

    @field_validator("q")
    @classmethod
    def _busqueda(cls, v):
        if v is not None and not BUSQUEDA_RE.fullmatch(v):
            raise ValueError("Búsqueda no válida")
        return v

    @model_validator(mode="after")
    def _rango(self):
        if (
            self.precio_min is not None
            and self.precio_max is not None
            and self.precio_min > self.precio_max
        ):
            raise ValueError("Rango de precio inválido")
        return self

import re
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9.-]{1,190}\.[A-Za-z]{2,}$")
TEL_RE = re.compile(r"^\+52\d{10}$", re.ASCII)
NOMBRE_RE = re.compile(r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ'. -]{3,80}$")
BUSQUEDA_RE = re.compile(r"^[A-Za-z0-9ÁÉÍÓÚÜÑáéíóúüñ .+-]{2,50}$")
ENTERO_RE = re.compile(r"^\d{1,7}$", re.ASCII)

Categoria = Literal[
    "Electrónica", "Electrodomésticos", "Ropa y Accesorios", "Hogar",
    "Deportes", "Juguetes", "Libros", "Belleza y Salud",
]


class Estricto(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


def _validar_identificador(v: str) -> str:
    v = v.strip()
    if EMAIL_RE.fullmatch(v):
        return v.lower()
    if TEL_RE.fullmatch(v):
        return v
    raise ValueError("Identificador no válido")


class RegistroIn(Estricto):
    nombre: str
    identificador: str = Field(max_length=254)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("nombre")
    @classmethod
    def _nombre(cls, v):
        if not NOMBRE_RE.fullmatch(v):
            raise ValueError("Nombre no válido")
        return v

    @field_validator("identificador")
    @classmethod
    def _identificador(cls, v):
        return _validar_identificador(v)

    @field_validator("password")
    @classmethod
    def _password(cls, v):
        if not (re.search(r"[A-Za-z]", v) and re.search(r"\d", v)):
            raise ValueError("Contraseña débil")
        return v


class LoginIn(Estricto):
    identificador: str = Field(max_length=254)
    password: str = Field(min_length=1, max_length=128)

    @field_validator("identificador")
    @classmethod
    def _identificador(cls, v):
        return _validar_identificador(v)


class FiltrosProductos(Estricto):
    db: Literal["mysql", "postgres", "dynamo"] = "mysql"
    categoria: Optional[Categoria] = None
    q: Optional[str] = None
    precio_min: Optional[int] = Field(None, ge=0, le=1_000_000)
    precio_max: Optional[int] = Field(None, ge=0, le=1_000_000)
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
        if isinstance(v, str) and ENTERO_RE.fullmatch(v):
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

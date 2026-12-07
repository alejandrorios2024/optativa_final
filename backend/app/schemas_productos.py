from pydantic import Field, field_validator

from app.schemas import Categoria, Estricto
from app.schemas_publicaciones import TITULO_RE


class ProductoIn(Estricto):
    name: str = Field(max_length=100)
    category: Categoria
    price: int = Field(strict=True, ge=0, le=100_000_000)
    stock: int = Field(strict=True, ge=0, le=1_000_000)

    @field_validator("name")
    @classmethod
    def _name(cls, v):
        if not TITULO_RE.fullmatch(v):
            raise ValueError("Nombre no válido")
        return v

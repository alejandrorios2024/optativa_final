from pydantic import Field, field_validator

from app.schemas import Estricto
from app.schemas_publicaciones import PROHIBIDOS


class MensajeIn(Estricto):
    texto: str = Field(min_length=1, max_length=1000)

    @field_validator("texto")
    @classmethod
    def _texto(cls, v):
        if PROHIBIDOS.search(v):
            raise ValueError("Mensaje no válido")
        return v


class IniciarIn(MensajeIn):
    publicacion_id: int = Field(strict=True, ge=1, le=9_000_000_000_000_000_000)

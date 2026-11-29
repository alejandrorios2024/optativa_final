import io

from PIL import Image, ImageOps

LIMITE_PIXELES = 40_000_000
FORMATOS = {"JPEG", "PNG", "WEBP"}
LADO_GRANDE = 1600
LADO_MINI = 400
LADO_MINIMO = 100

Image.MAX_IMAGE_PIXELS = LIMITE_PIXELES


class ImagenInvalida(ValueError):
    pass


def _jpeg(img, lado: int) -> bytes:
    copia = img.copy()
    copia.thumbnail((lado, lado))
    salida = io.BytesIO()
    copia.save(salida, "JPEG", quality=85, optimize=True)  # sin EXIF: no se copia
    return salida.getvalue()


def procesar(datos: bytes):
    """Valida que sea una imagen real y devuelve (grande, miniatura) en JPEG limpio."""
    try:
        with Image.open(io.BytesIO(datos)) as original:
            if original.format not in FORMATOS:
                raise ImagenInvalida("Formato no permitido")
            if original.width * original.height > LIMITE_PIXELES:
                raise ImagenInvalida("Imagen demasiado grande")
            original.load()
            limpia = ImageOps.exif_transpose(original).convert("RGB")
    except ImagenInvalida:
        raise
    except Exception as exc:
        raise ImagenInvalida("Imagen no válida") from exc

    if min(limpia.size) < LADO_MINIMO:
        raise ImagenInvalida("Imagen muy pequeña")
    return _jpeg(limpia, LADO_GRANDE), _jpeg(limpia, LADO_MINI)

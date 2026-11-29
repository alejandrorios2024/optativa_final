import datetime as dt

CATEGORIAS = [
    "Electrónica", "Electrodomésticos", "Ropa y Accesorios", "Hogar",
    "Deportes", "Juguetes", "Libros", "Belleza y Salud",
]
ESTADOS_ARTICULO = ["Nuevo", "Usado - Como nuevo", "Usado - Buen estado", "Usado - Aceptable"]
TIPOS_VEHICULO = ["Auto", "Camioneta", "Motocicleta", "Camión", "Otro"]
TIPOS_PROPIEDAD = ["Casa", "Departamento", "Terreno", "Local comercial", "Oficina"]
OPERACIONES = ["Venta", "Alquiler"]
ANIOS = list(range(dt.date.today().year + 1, 1949, -1))
PROPIETARIOS = [1, 2, 3, 4, 5]

UBICACION_DEFECTO = ("Jiutepec", "62550")
MAX_FOTOS_ARTICULO = 10
MAX_FOTOS_VEHICULO = 20

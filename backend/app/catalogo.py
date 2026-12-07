"""Generador determinista de productos de ejemplo (estilo marketplace)."""
import random

COLORES = ["Negro", "Blanco", "Azul", "Rojo", "Gris", "Plata", "Dorado", "Verde", "Rosa", "Morado"]
CONDICIONES = ["Nuevo", "Seminuevo", "Usado", "Como nuevo", "Open box"]
PESOS = [40, 15, 25, 12, 8]
FACTOR = {"Nuevo": 1.0, "Como nuevo": 0.85, "Open box": 0.8, "Seminuevo": 0.7, "Usado": 0.5}
CON_COLOR = {"Electrónica", "Electrodomésticos", "Ropa y Accesorios", "Hogar", "Deportes", "Juguetes"}

NOMBRES = ["Carlos", "María", "José", "Ana", "Luis", "Laura", "Jorge", "Sofía", "Miguel", "Daniela",
           "Fernando", "Paola", "Ricardo", "Andrea", "Alejandro", "Valeria", "Diego", "Karla",
           "Héctor", "Mariana", "Raúl", "Elena", "Pablo", "Gabriela", "Iván"]
APELLIDOS = ["Hernández", "García", "Martínez", "López", "González", "Pérez", "Rodríguez", "Sánchez",
             "Ramírez", "Flores", "Torres", "Díaz", "Reyes", "Morales", "Cruz", "Ortiz", "Gutiérrez",
             "Mendoza", "Ruiz", "Aguilar", "Castillo", "Vargas", "Romero", "Jiménez", "Rojas"]

# (tipo, marcas, variantes, (precio_min, precio_max))
CATALOGO = {
    "Electrónica": [
        ("Celular", ["Samsung Galaxy", "iPhone", "Xiaomi Redmi", "Motorola Moto", "Huawei", "Oppo", "Realme", "Honor", "ZTE"], ["64GB", "128GB", "256GB"], (1200, 28000)),
        ("Audífonos", ["Sony", "JBL", "Apple", "Xiaomi", "Samsung", "Anker", "Skullcandy", "Logitech", "Philips"], ["Bluetooth", "inalámbricos", "con cancelación de ruido", "deportivos", "gamer"], (150, 6500)),
        ("Laptop", ["HP", "Dell", "Lenovo", "Asus", "Acer", "MSI", "Huawei"], ["8GB RAM", "16GB RAM", "Core i5", "Core i7", "Ryzen 5", "Ryzen 7"], (4500, 45000)),
        ("Tablet", ["Samsung", "Lenovo", "Apple iPad", "Xiaomi", "Huawei", "Amazon Fire"], ["32GB", "64GB", "128GB", "10 pulgadas"], (1200, 18000)),
        ("Smart TV", ["Samsung", "LG", "Sony", "Hisense", "TCL", "Xiaomi", "Philips"], ["32 pulgadas", "43 pulgadas", "50 pulgadas", "55 pulgadas", "65 pulgadas"], (3000, 28000)),
        ("Consola", ["PlayStation 5", "PlayStation 4", "Xbox Series S", "Xbox One", "Nintendo Switch"], ["con 2 controles", "con juegos", "edición digital", "1TB"], (3500, 14000)),
        ("Smartwatch", ["Apple Watch", "Samsung Galaxy Watch", "Xiaomi", "Huawei", "Amazfit", "Garmin"], ["GPS", "resistente al agua", "44mm", "40mm"], (500, 9000)),
        ("Bocina Bluetooth", ["JBL", "Sony", "Bose", "Xiaomi", "Anker", "Marshall"], ["portátil", "resistente al agua", "con luces", "potente"], (250, 5500)),
        ("Cámara", ["Canon", "Nikon", "Sony", "GoPro", "Fujifilm", "Panasonic"], ["réflex", "mirrorless", "deportiva", "con lente 18-55mm"], (1500, 38000)),
        ("Monitor", ["Samsung", "LG", "Dell", "Asus", "Acer", "AOC"], ["24 pulgadas", "27 pulgadas", "curvo", "144Hz"], (1500, 12000)),
        ("Teclado mecánico", ["Logitech", "Redragon", "Razer", "HyperX", "Corsair"], ["RGB", "inalámbrico", "60%"], (300, 3500)),
        ("Mouse gamer", ["Logitech", "Redragon", "Razer", "HyperX", "Corsair"], ["RGB", "inalámbrico", "ergonómico"], (150, 2500)),
        ("Power bank", ["Anker", "Xiaomi", "Baseus", "Samsung"], ["10000mAh", "20000mAh", "carga rápida"], (150, 1200)),
        ("Dron", ["DJI", "Holy Stone", "Potensic", "Parrot"], ["con cámara 4K", "plegable", "con 2 baterías"], (1200, 22000)),
        ("Autoestéreo", ["Pioneer", "Kenwood", "Sony", "JVC"], ["con Bluetooth", "pantalla táctil", "con USB", "Android Auto"], (500, 6500)),
        ("Cámara de reversa", ["Steren", "Pioneer", "Genérica"], ["inalámbrica", "con pantalla", "visión nocturna"], (250, 2500)),
        ("Router WiFi", ["TP-Link", "Asus", "Netgear", "Huawei"], ["doble banda", "mesh", "WiFi 6"], (300, 4500)),
    ],
    "Electrodomésticos": [
        ("Licuadora", ["Oster", "Hamilton Beach", "Taurus", "Philips", "Ninja", "Black+Decker"], ["de vaso de vidrio", "de 10 velocidades", "de 1.5 litros", "personal"], (350, 3500)),
        ("Refrigerador", ["Mabe", "LG", "Samsung", "Whirlpool", "Daewoo", "Hisense"], ["14 pies", "18 pies", "dos puertas", "frigobar"], (3500, 28000)),
        ("Lavadora", ["Mabe", "LG", "Samsung", "Whirlpool", "Easy"], ["19 kg", "22 kg", "carga frontal", "automática"], (4000, 20000)),
        ("Microondas", ["Samsung", "LG", "Panasonic", "Hamilton Beach", "Daewoo"], ["20 litros", "30 litros", "con grill", "digital"], (1200, 5500)),
        ("Estufa", ["Mabe", "Acros", "Whirlpool", "Koblenz"], ["4 quemadores", "6 quemadores", "de acero inoxidable", "empotrable"], (2500, 14000)),
        ("Cafetera", ["Oster", "Nespresso", "Hamilton Beach", "Black+Decker", "Dolce Gusto"], ["de goteo", "de cápsulas", "espresso", "12 tazas"], (350, 7000)),
        ("Freidora de aire", ["Ninja", "Philips", "Oster", "Cosori", "Black+Decker"], ["4 litros", "6 litros", "digital", "doble canasta"], (700, 4500)),
        ("Batidora", ["KitchenAid", "Oster", "Hamilton Beach", "Taurus"], ["de pedestal", "de mano", "10 velocidades"], (400, 9000)),
        ("Aspiradora", ["Dyson", "Xiaomi", "Philips", "Black+Decker", "Electrolux"], ["inalámbrica", "robot", "de mano", "con filtro HEPA"], (600, 12000)),
        ("Ventilador", ["Lasko", "Taurus", "Honeywell", "Xiaomi"], ["de pedestal", "de torre", "de mesa", "con control remoto"], (300, 2500)),
        ("Aire acondicionado", ["LG", "Samsung", "Mirage", "Carrier", "Hisense"], ["1 tonelada", "1.5 toneladas", "inverter", "minisplit"], (5000, 18000)),
        ("Horno eléctrico", ["Oster", "Black+Decker", "Hamilton Beach", "Taurus"], ["de 30 litros", "con convección", "tostador"], (600, 4000)),
        ("Extractor de jugos", ["Oster", "Philips", "Hamilton Beach", "Ninja"], ["de prensado en frío", "centrífugo", "de cítricos"], (300, 3500)),
        ("Olla de presión", ["Instant Pot", "Oster", "Cinsa", "Presto"], ["eléctrica", "6 litros", "multifuncional"], (400, 3500)),
    ],
    "Ropa y Accesorios": [
        ("Tenis", ["Nike", "Adidas", "Puma", "Reebok", "Vans", "Converse", "New Balance"], ["Talla 6", "Talla 7", "Talla 8", "Talla 9", "Talla 10"], (400, 3500)),
        ("Chamarra", ["Nike", "Adidas", "Zara", "H&M", "The North Face", "Levi's"], ["Talla CH", "Talla M", "Talla G", "impermeable", "de mezclilla"], (300, 3500)),
        ("Jeans", ["Levi's", "Wrangler", "Zara", "H&M", "Guess", "Lee"], ["Talla 28", "Talla 30", "Talla 32", "Talla 34", "entubado"], (200, 1800)),
        ("Vestido", ["Zara", "H&M", "Shein", "Forever 21", "Mango"], ["Talla CH", "Talla M", "Talla G", "de fiesta", "casual"], (150, 2200)),
        ("Playera", ["Nike", "Adidas", "Puma", "H&M", "Under Armour"], ["Talla CH", "Talla M", "Talla G", "deportiva", "de algodón"], (80, 900)),
        ("Sudadera", ["Nike", "Adidas", "Champion", "Puma", "H&M"], ["Talla M", "Talla G", "con capucha", "afelpada"], (200, 1800)),
        ("Mochila", ["Nike", "Adidas", "Samsonite", "Totto", "Jansport"], ["para laptop", "escolar", "de viaje", "impermeable"], (200, 2500)),
        ("Bolsa de mano", ["Guess", "Michael Kors", "Coach", "Zara", "Nine West"], ["de piel", "mediana", "con cadena", "tipo tote"], (300, 6000)),
        ("Lentes de sol", ["Ray-Ban", "Oakley", "Guess", "Carrera", "Polaroid"], ["polarizados", "aviador", "deportivos"], (200, 3500)),
        ("Reloj", ["Casio", "Seiko", "Citizen", "Fossil", "Guess", "Timex"], ["analógico", "digital", "de acero", "para caballero", "para dama"], (300, 9000)),
        ("Botas", ["Timberland", "Caterpillar", "Dr. Martens", "Flexi"], ["Talla 7", "Talla 8", "Talla 9", "de piel", "de trabajo"], (400, 3500)),
        ("Cartera", ["Guess", "Tommy Hilfiger", "Levi's", "Fossil"], ["de piel", "con broche", "para caballero", "para dama"], (150, 1800)),
    ],
    "Hogar": [
        ("Sillón", ["Ikea", "Dico", "Cassa", "Home Collection", "Artesanal"], ["de 3 plazas", "reclinable", "de piel", "esquinero"], (1500, 18000)),
        ("Mesa de comedor", ["Ikea", "Dico", "Cassa", "Artesanal", "Vintage"], ["para 4 personas", "para 6 personas", "de madera", "de vidrio"], (1500, 14000)),
        ("Cama", ["Ikea", "Dico", "Cassa", "Artesanal"], ["individual", "matrimonial", "queen size", "king size"], (1500, 16000)),
        ("Colchón", ["Spring Air", "Sealy", "Serta", "Dormimundo", "Ikea"], ["individual", "matrimonial", "queen size", "ortopédico"], (1500, 15000)),
        ("Ropero", ["Ikea", "Dico", "Cassa", "Artesanal"], ["de 2 puertas", "de 3 puertas", "de madera", "con espejo"], (1500, 12000)),
        ("Escritorio", ["Ikea", "Dico", "Cassa", "Artesanal"], ["de madera", "para computadora", "esquinero", "plegable"], (600, 7000)),
        ("Librero", ["Ikea", "Dico", "Cassa", "Artesanal"], ["de 5 niveles", "de madera", "de metal", "moderno"], (400, 5000)),
        ("Lámpara", ["Ikea", "Philips", "Steren", "Artesanal"], ["de mesa", "de pie", "LED", "colgante"], (150, 3000)),
        ("Tapete", ["Ikea", "Home Collection", "Artesanal", "Cassa"], ["grande", "mediano", "persa", "antiderrapante"], (200, 5000)),
        ("Juego de sábanas", ["Vianney", "Cassa", "Home Collection", "Ikea"], ["individual", "matrimonial", "queen size", "de algodón"], (200, 2500)),
        ("Silla de oficina", ["Ikea", "Dico", "Cassa", "Vinci"], ["ergonómica", "ejecutiva", "con descansabrazos", "giratoria"], (600, 7000)),
        ("Cortinas", ["Ikea", "Home Collection", "Cassa", "Artesanal"], ["blackout", "de lino", "con argollas", "par"], (150, 2500)),
    ],
    "Deportes": [
        ("Bicicleta de montaña", ["Trek", "Giant", "Specialized", "Benotto", "Mercurio", "Cannondale"], ["rodada 26", "rodada 27.5", "rodada 29", "21 velocidades"], (1800, 35000)),
        ("Bicicleta eléctrica", ["Xiaomi", "Giant", "Benotto", "Genérica"], ["plegable", "rodada 26", "con batería extra"], (8000, 40000)),
        ("Scooter eléctrico", ["Xiaomi", "Segway", "Ninebot", "Genérico"], ["plegable", "para adulto", "de 350W"], (3500, 14000)),
        ("Caminadora", ["Bodytrack", "Athletic", "NordicTrack", "Sportek"], ["eléctrica", "plegable", "con inclinación"], (4000, 20000)),
        ("Mancuernas", ["Athletic", "Bodytrack", "Genéricas"], ["de 5 kg", "de 10 kg", "ajustables", "par"], (200, 3500)),
        ("Banca de pesas", ["Athletic", "Bodytrack", "Genérica"], ["ajustable", "con rack", "plegable"], (1200, 6500)),
        ("Balón de futbol", ["Nike", "Adidas", "Puma", "Voit"], ["número 5", "profesional", "de entrenamiento"], (150, 1500)),
        ("Raqueta de tenis", ["Wilson", "Babolat", "Head", "Yonex"], ["profesional", "para principiante", "juvenil"], (500, 5000)),
        ("Tienda de campaña", ["Coleman", "Quechua", "The North Face", "Genérica"], ["para 2 personas", "para 4 personas", "impermeable"], (600, 6500)),
        ("Casco para moto", ["Shoei", "Bell", "LS2", "AGV", "Italika"], ["integral", "abatible", "Talla M", "Talla L"], (400, 7500)),
        ("Guantes de box", ["Everlast", "Venum", "Title", "Genéricos"], ["de 12 oz", "de 14 oz", "de piel"], (250, 2500)),
        ("Patines", ["Rollerblade", "Oxelo", "Genéricos"], ["en línea", "ajustables", "de 4 ruedas"], (400, 3500)),
        ("Llantas para auto", ["Michelin", "Bridgestone", "Goodyear", "Pirelli", "Continental"], ["rin 15", "rin 16", "rin 17", "juego de 4"], (1500, 14000)),
        ("Rines para auto", ["BBS", "OZ", "Genéricos", "Enkei"], ["rin 15", "rin 16", "rin 17", "juego de 4"], (2500, 20000)),
    ],
    "Juguetes": [
        ("Carrito de control remoto", ["Hot Wheels", "Traxxas", "Genérico", "Hasbro"], ["todo terreno", "a escala 1/16", "recargable"], (150, 3500)),
        ("Muñeca", ["Mattel", "Hasbro", "Genérica", "Fisher-Price"], ["con accesorios", "interactiva", "de colección"], (150, 2000)),
        ("Set de bloques de construcción", ["LEGO", "Mega Bloks", "Genérico"], ["de 500 piezas", "de 1000 piezas", "para niños"], (200, 4500)),
        ("Peluche", ["Genérico", "Artesanal", "Fisher-Price"], ["gigante", "mediano", "pequeño", "musical"], (80, 1200)),
        ("Juego de mesa", ["Hasbro", "Mattel", "Ravensburger", "Genérico"], ["familiar", "de estrategia", "de cartas", "clásico"], (150, 1800)),
        ("Rompecabezas", ["Ravensburger", "Educa", "Genérico"], ["de 500 piezas", "de 1000 piezas", "infantil"], (100, 900)),
        ("Triciclo", ["Fisher-Price", "Bell", "Genérico"], ["con manubrio", "para bebé", "de metal"], (350, 2500)),
        ("Pista de autos", ["Hot Wheels", "Carrera", "Genérica"], ["con loop", "eléctrica", "de 2 carriles"], (250, 3500)),
        ("Figura de acción", ["Hasbro", "Mattel", "Bandai", "Genérica"], ["articulada", "de colección", "con accesorios"], (100, 3000)),
        ("Cocinita de juguete", ["Fisher-Price", "Step2", "Genérica"], ["de madera", "con luces y sonido", "con accesorios"], (350, 3500)),
        ("Patineta", ["Tony Hawk", "Element", "Genérica"], ["de 31 pulgadas", "de madera", "para principiante"], (300, 3000)),
    ],
    "Libros": [
        ("Novela de misterio", ["Editorial Planeta", "Penguin", "Alfaguara", "Anagrama"], ["Pasta dura", "Edición de bolsillo", "Tomo 1"], (60, 450)),
        ("Novela de ciencia ficción", ["Editorial Planeta", "Penguin", "Minotauro", "Alfaguara"], ["Pasta dura", "Edición de bolsillo", "Saga completa"], (60, 600)),
        ("Libro de texto de matemáticas", ["Pearson", "McGraw-Hill", "Santillana", "Larousse"], ["Nivel secundaria", "Nivel preparatoria", "Universitario"], (80, 900)),
        ("Libro de cocina", ["Larousse", "Planeta", "Penguin"], ["Recetas mexicanas", "Repostería", "Cocina rápida"], (80, 600)),
        ("Libro infantil ilustrado", ["Santillana", "Planeta", "Penguin", "Fondo de Cultura Económica"], ["Pasta dura", "Para colorear", "Cuentos clásicos"], (50, 350)),
        ("Manga", ["Panini", "Kamite", "Viz Media", "Norma"], ["Tomo 1", "Tomo 5", "Colección completa", "Edición especial"], (80, 2500)),
        ("Cómic", ["Panini", "Marvel", "DC", "Image"], ["Tomo recopilatorio", "Edición de lujo", "Pasta dura"], (100, 1500)),
        ("Enciclopedia", ["Larousse", "Océano", "Salvat", "Santillana"], ["Colección de 10 tomos", "Edición ilustrada", "Juvenil"], (300, 3500)),
        ("Libro de desarrollo personal", ["Penguin", "Planeta", "Grijalbo", "Aguilar"], ["Pasta blanda", "Edición de bolsillo", "Audiolibro incluido"], (80, 500)),
        ("Diccionario", ["Larousse", "Santillana", "Oxford", "Collins"], ["Español-Inglés", "Ilustrado", "Escolar", "Edición bolsillo"], (80, 600)),
    ],
    "Belleza y Salud": [
        ("Perfume", ["Carolina Herrera", "Dior", "Paco Rabanne", "Calvin Klein", "Natura", "Avon", "Hugo Boss"], ["para dama", "para caballero", "100 ml", "50 ml"], (250, 3800)),
        ("Secadora de cabello", ["Babyliss", "Remington", "Philips", "Gama", "Conair"], ["profesional", "iónica", "de viaje", "2000W"], (250, 3000)),
        ("Plancha de cabello", ["Babyliss", "Remington", "Gama", "Conair", "GHD"], ["de cerámica", "profesional", "de titanio"], (250, 3500)),
        ("Kit de maquillaje", ["Maybelline", "Nyx", "Revlon", "Avon", "Natura"], ["completo", "para principiante", "profesional", "de viaje"], (150, 2500)),
        ("Crema facial", ["Nivea", "Garnier", "Neutrogena", "Dove", "Natura"], ["hidratante", "antiedad", "con protector solar", "50 ml"], (80, 900)),
        ("Báscula digital", ["Xiaomi", "Omron", "Taylor", "Genérica"], ["de baño", "inteligente", "de cocina", "de vidrio"], (150, 1500)),
        ("Baumanómetro", ["Omron", "Beurer", "Genérico"], ["de brazo", "de muñeca", "digital"], (350, 1800)),
        ("Termómetro digital", ["Omron", "Braun", "Genérico"], ["infrarrojo", "de frente", "de oído"], (100, 1200)),
        ("Masajeador", ["Homedics", "Xiaomi", "Genérico", "Philips"], ["de cuello", "de pistola", "eléctrico", "para pies"], (200, 3500)),
        ("Suplemento de proteína", ["Optimum Nutrition", "Dymatize", "MuscleTech", "Genérica"], ["sabor chocolate", "sabor vainilla", "2 kg", "5 lb"], (400, 1800)),
        ("Cepillo eléctrico", ["Oral-B", "Philips", "Xiaomi", "Colgate"], ["recargable", "sónico", "con 2 cabezales"], (200, 2500)),
        ("Humidificador", ["Xiaomi", "Honeywell", "Vicks", "Genérico"], ["ultrasónico", "de 4 litros", "con luz"], (250, 1800)),
        ("Andadera", ["Genérica", "Drive", "Invacare"], ["plegable", "con ruedas", "de aluminio"], (400, 2500)),
    ],
}


def generar(total, id_base, semilla=2026):
    """Genera `total` productos con ids consecutivos desde `id_base` (siempre los mismos)."""
    rng = random.Random(semilla)
    categorias = list(CATALOGO)
    for i in range(total):
        cat = rng.choice(categorias)
        tipo, marcas, variantes, (pmin, pmax) = rng.choice(CATALOGO[cat])
        cond = rng.choices(CONDICIONES, weights=PESOS)[0]
        partes = [tipo, rng.choice(marcas), rng.choice(variantes)]
        if cat in CON_COLOR:
            partes.append(rng.choice(COLORES))
        nombre = (" ".join(partes) + " - " + cond)[:100]
        base = rng.triangular(pmin, pmax, pmin + (pmax - pmin) * 0.2)
        precio = max(10, int(round(base * FACTOR[cond] / 10.0)) * 10)
        yield {
            "id": id_base + i,
            "name": nombre,
            "category": cat,
            "price": min(precio, 1_000_000),
            "stock": rng.choice([1, 1, 1, 1, 2, 2, 3, 5, 8, 10, 20]),
            "seller": f"{rng.choice(NOMBRES)} {rng.choice(APELLIDOS)}",
        }

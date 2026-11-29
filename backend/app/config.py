import os

from dotenv import load_dotenv

load_dotenv()

ES_PROD = os.getenv("ENV", "dev") == "prod"
JWT_SECRET = os.getenv("JWT_SECRET", "")
JWT_MINUTOS = int(os.getenv("JWT_MINUTOS", "30"))
MAX_INTENTOS = 5
BLOQUEO_MINUTOS = 15

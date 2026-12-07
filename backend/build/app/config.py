import json
import os
from functools import lru_cache

import boto3
from dotenv import load_dotenv

load_dotenv()

AWS_REGION = os.getenv("AWS_REGION", "us-east-2")
ES_PROD = os.getenv("ENV", "dev") == "prod"
JWT_MINUTOS = int(os.getenv("JWT_MINUTOS", "30"))
MAX_INTENTOS = 5
BLOQUEO_MINUTOS = 15

S3_BUCKET_FOTOS = os.getenv("S3_BUCKET_FOTOS", "marketplace-fotos-fk02cavs")
DYNAMO_TABLE = os.getenv("DYNAMO_TABLE", "products")

MYSQL_SECRET_ID = os.getenv(
    "MYSQL_SECRET_ID",
    "arn:aws:secretsmanager:us-east-2:579459231101:secret:rds!db-892499b0-3ed5-46d6-8c0f-c40d82a6364c-AKW90j",
)
PG_SECRET_ID = os.getenv(
    "PG_SECRET_ID",
    "rds!db-6329e4df-96ed-46ed-9d2c-7bea0e4218b3",
)
JWT_SECRET_ID = os.getenv("JWT_SECRET_ID", "marketplace/jwt")


@lru_cache(maxsize=16)
def get_secret_json(secret_id: str) -> dict:
    client = boto3.client("secretsmanager", region_name=AWS_REGION)
    resp = client.get_secret_value(SecretId=secret_id)
    raw = resp.get("SecretString", "{}")
    return json.loads(raw)


def get_jwt_secret() -> str:
    env_val = os.getenv("JWT_SECRET", "")
    if env_val:
        return env_val
    if os.getenv("USE_SECRETS_MANAGER", "true").lower() == "true" and JWT_SECRET_ID:
        data = get_secret_json(JWT_SECRET_ID)
        return data.get("JWT_SECRET") or data.get("jwt_secret") or next(iter(data.values()), "")
    return ""


JWT_SECRET = get_jwt_secret()

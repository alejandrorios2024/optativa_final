"""Diagnóstico desde tu Mac. No imprime contraseñas ni valores de secretos."""
import os
import socket

import boto3
from botocore.exceptions import ClientError
from dotenv import load_dotenv

load_dotenv()
REGION = os.getenv("AWS_REGION", "us-east-2")
TABLA = os.getenv("DYNAMO_TABLE", "products")
BUCKET = os.getenv("S3_BUCKET_FOTOS", "")
SECRETOS = [s for s in (os.getenv("MYSQL_SECRET_ID"), os.getenv("PG_SECRET_ID"),
                        os.getenv("JWT_SECRET_ID", "marketplace/jwt")) if s]
INSTANCIAS = ("marketplace-mysql", "marketplace-postgres")

sesion = boto3.Session(region_name=REGION)
filas, endpoints = [], {}


def causa(exc):
    if isinstance(exc, ClientError):
        error = exc.response.get("Error", {})
        mensaje, codigo = error.get("Message", "").lower(), error.get("Code", "")
        if "service control polic" in mensaje:
            return "BLOQUEADO por una SCP de la organización (no se arregla con IAM)"
        if "explicit deny" in mensaje:
            return "DENEGADO explícitamente por una política"
        if codigo in ("AccessDenied", "AccessDeniedException", "UnauthorizedOperation"):
            return f"SIN PERMISO ({codigo})"
        return codigo or type(exc).__name__
    return f"{type(exc).__name__}: {str(exc)[:90]}"


def probar(nombre, funcion):
    try:
        filas.append((nombre, "✅", funcion() or "OK"))
    except Exception as exc:
        filas.append((nombre, "❌", causa(exc)))


def identidad():
    return sesion.client("sts").get_caller_identity()["Arn"]


def dynamo_tabla():
    t = sesion.client("dynamodb").describe_table(TableName=TABLA)["Table"]
    clave = ",".join(f"{k['AttributeName']}({k['KeyType']})" for k in t["KeySchema"])
    modo = t.get("BillingModeSummary", {}).get("BillingMode", "PROVISIONED")
    return f"{t['TableStatus']} · clave {clave} · {modo} · {t.get('ItemCount', 0)} items"


def dynamo_pitr():
    d = sesion.client("dynamodb").describe_continuous_backups(TableName=TABLA)
    return d["ContinuousBackupsDescription"]["PointInTimeRecoveryDescription"]["PointInTimeRecoveryStatus"]


def dynamo_escritura():
    tabla = sesion.resource("dynamodb").Table(TABLA)
    tabla.put_item(Item={"id": 999999999, "name": "prueba"})
    leido = tabla.get_item(Key={"id": 999999999}).get("Item")
    tabla.delete_item(Key={"id": 999999999})
    return "escribir, leer y borrar" if leido else "escribió pero no pudo leer"


def rds_info(nombre):
    i = sesion.client("rds").describe_db_instances(DBInstanceIdentifier=nombre)["DBInstances"][0]
    ep = i.get("Endpoint", {})
    endpoints[nombre] = (ep.get("Address"), ep.get("Port"))
    return (f"{i['DBInstanceStatus']} · público={i['PubliclyAccessible']} · "
            f"IAM-auth={i.get('IAMDatabaseAuthenticationEnabled')} · "
            f"contraseña en Secrets Manager={'MasterUserSecret' in i}")


def leer_secreto(sid):
    sesion.client("secretsmanager").get_secret_value(SecretId=sid)  # el valor se descarta
    return "se puede leer"


def funciones():
    nombres = [f["FunctionName"] for f in sesion.client("lambda").list_functions()["Functions"]]
    return ", ".join(nombres) or "ninguna creada"


def roles():
    todos = sesion.client("iam").list_roles(MaxItems=200)["Roles"]
    buenos = [r["RoleName"] for r in todos
              if "lambda" in r["RoleName"].lower() or "marketplace" in r["RoleName"].lower()]
    return ", ".join(buenos) or "ninguno con 'lambda' o 'marketplace' en el nombre"


def bucket():
    sesion.client("s3").head_bucket(Bucket=BUCKET)
    return "accesible"


def tcp(host, puerto):
    try:
        with socket.create_connection((host, int(puerto)), timeout=4):
            return "abierto"
    except socket.gaierror:
        raise RuntimeError("no resuelve el nombre")
    except OSError:
        raise RuntimeError("timeout o bloqueado (esperado si la RDS es privada)")


probar("Identidad AWS", identidad)
probar(f"DynamoDB tabla {TABLA}", dynamo_tabla)
probar("DynamoDB recuperación PITR", dynamo_pitr)
probar("DynamoDB escritura de prueba", dynamo_escritura)
for n in INSTANCIAS:
    probar(f"RDS {n}", lambda n=n: rds_info(n))
for sid in SECRETOS:
    probar(f"Secreto ...{sid.split(':')[-1][:28]}", lambda sid=sid: leer_secreto(sid))
probar("Lambdas existentes", funciones)
probar("Roles IAM relacionados", roles)
if BUCKET:
    probar(f"S3 {BUCKET}", bucket)
for nombre, puerto in (("marketplace-mysql", 3306), ("marketplace-postgres", 5432)):
    host = endpoints.get(nombre, (None,))[0] or os.getenv("MYSQL_HOST" if "mysql" in nombre else "PG_HOST")
    if host:
        probar(f"Red desde tu Mac → {nombre}:{puerto}", lambda h=host, p=puerto: tcp(h, p))

print()
for nombre, icono, detalle in filas:
    print(f"{icono} {nombre:<42} {detalle}")

import datetime as dt

from fastapi import APIRouter, HTTPException

from app.config import BLOQUEO_MINUTOS, MAX_INTENTOS
from app.db import pg_conn
from app.schemas import LoginIn, RegistroIn
from app.security import (
    DUMMY_HASH,
    crear_token,
    hashear_password,
    verificar_password,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/registro", status_code=201)
def registro(datos: RegistroIn):
    hash_password = hashear_password(datos.password)
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (nombre, identificador, password_hash) "
            "VALUES (%s, %s, %s) ON CONFLICT (identificador) DO NOTHING RETURNING id",
            (datos.nombre, datos.identificador, hash_password),
        )
        fila = cur.fetchone()
        conn.commit()
    if not fila:
        # Mensaje genérico: no revela si la cuenta ya existía
        raise HTTPException(status_code=409, detail="No fue posible crear la cuenta")
    return {"ok": True}


@router.post("/login")
def login(datos: LoginIn):
    with pg_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT id, nombre, password_hash, bloqueado_hasta FROM users "
            "WHERE identificador = %s",
            (datos.identificador,),
        )
        u = cur.fetchone()

        if not u:
            verificar_password(DUMMY_HASH, datos.password)  # mismo tiempo de respuesta
            raise HTTPException(status_code=401, detail="Credenciales inválidas")

        ahora = dt.datetime.now(dt.timezone.utc)
        if u["bloqueado_hasta"] and u["bloqueado_hasta"] > ahora:
            raise HTTPException(status_code=429, detail="Demasiados intentos")

        if not verificar_password(u["password_hash"], datos.password):
            cur.execute(
                "UPDATE users SET intentos_fallidos = intentos_fallidos + 1, "
                "bloqueado_hasta = CASE WHEN intentos_fallidos + 1 >= %s "
                "THEN now() + make_interval(mins => %s) ELSE bloqueado_hasta END "
                "WHERE id = %s",
                (MAX_INTENTOS, BLOQUEO_MINUTOS, u["id"]),
            )
            conn.commit()
            raise HTTPException(status_code=401, detail="Credenciales inválidas")

        cur.execute(
            "UPDATE users SET intentos_fallidos = 0, bloqueado_hasta = NULL WHERE id = %s",
            (u["id"],),
        )
        conn.commit()

    return {
        "access_token": crear_token(u["id"]),
        "token_type": "bearer",
        "nombre": u["nombre"],
    }

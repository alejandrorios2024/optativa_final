import datetime as dt

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import JWT_MINUTOS, JWT_SECRET

if len(JWT_SECRET) < 32:
    raise RuntimeError("JWT_SECRET debe tener al menos 32 caracteres")

_ph = PasswordHasher()
# Hash falso para igualar tiempos cuando el usuario no existe
DUMMY_HASH = _ph.hash("contrasena-falsa-sin-uso-123")
_bearer = HTTPBearer(auto_error=False)


def hashear_password(password: str) -> str:
    return _ph.hash(password)


def verificar_password(hash_guardado: str, password: str) -> bool:
    try:
        return _ph.verify(hash_guardado, password)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def crear_token(user_id: int) -> str:
    ahora = dt.datetime.now(dt.timezone.utc)
    payload = {
        "sub": str(user_id),
        "iat": ahora,
        "exp": ahora + dt.timedelta(minutes=JWT_MINUTOS),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


def usuario_actual(
    cred: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> int:
    if cred is None:
        raise HTTPException(status_code=401, detail="No autorizado")
    try:
        payload = jwt.decode(
            cred.credentials,
            JWT_SECRET,
            algorithms=["HS256"],
            options={"require": ["exp", "sub"]},
        )
        return int(payload["sub"])
    except (jwt.PyJWTError, ValueError):
        raise HTTPException(status_code=401, detail="No autorizado")

from datetime import datetime, timedelta, timezone
import jwt
from pwdlib import PasswordHash
from pwdlib.hashers.bcrypt import BcryptHasher
from core.config import settings

password_hasher = PasswordHash((BcryptHasher(),))

ALGORITMO = "HS256"
MINUTOS_EXPIRACION = 60

def obtener_hash_password(password_plano: str) -> str:
    return password_hasher.hash(password_plano)

def verificar_password(password_plano: str, password_hash: str) -> bool:
    return password_hasher.verify(password_plano, password_hash)

def crear_access_token(datos: dict) -> str:
    a_codificar = datos.copy()
    expiracion = datetime.now(timezone.utc) + timedelta(minutes=MINUTOS_EXPIRACION)
    a_codificar.update({"exp": expiracion})

    token_jwt = jwt.encode(a_codificar, settings.SECRET_KEY, algorithm=ALGORITMO)
    return token_jwt
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from core.database import obtener_bd
from core.security import obtener_hash_password, verificar_password, crear_access_token
from models.usuario import Usuario as UsuarioModel
from schemas.usuarios import UsuarioCreate, UsuarioResponse, TokenResponse

router = APIRouter(prefix="/auth", tags=["Autenticación"])

@router.post("/registro", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED)
async def registrar_usuario(usuario: UsuarioCreate, db: AsyncSession = Depends(obtener_bd)):
    existe = await db.execute(select(UsuarioModel).where(UsuarioModel.email == usuario.email))
    if existe.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El correo ya está registrado."
        )

    nuevo_usuario = UsuarioModel(
        email=usuario.email,
        nombre=usuario.nombre,
        password_hash=obtener_hash_password(usuario.password),
        rol=usuario.rol,
    )
    db.add(nuevo_usuario)
    await db.commit()
    await db.refresh(nuevo_usuario)

    return nuevo_usuario

@router.post("/login", response_model=TokenResponse)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(obtener_bd)
):
    resultado = await db.execute(select(UsuarioModel).where(UsuarioModel.email == form_data.username))
    usuario_db = resultado.scalar_one_or_none()

    if not usuario_db or not verificar_password(form_data.password, usuario_db.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo o contraseña incorrectos"
        )

    token = crear_access_token(datos={"sub": usuario_db.email, "rol": usuario_db.rol})
    return {"access_token": token, "token_type": "bearer"}
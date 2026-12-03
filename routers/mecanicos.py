from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from core.database import obtener_bd
from dependencias import obtener_usuario_actual, requerir_gerente
from models.mecanico import Mecanico
from models.usuario import Usuario as UsuarioModel
from schemas.mecanicos import MecanicoCreate, MecanicoResponse

router = APIRouter(prefix="/mecanicos", tags=["mecanicos"])


@router.get(
    "/",
    response_model=list[MecanicoResponse],
    dependencies=[Depends(obtener_usuario_actual)],
)
async def listar_mecanicos(db: AsyncSession = Depends(obtener_bd)):
    resultado = await db.execute(select(Mecanico).where(Mecanico.activo.is_(True)))
    return resultado.scalars().all()


@router.post("", response_model=MecanicoResponse, status_code=status.HTTP_201_CREATED)
async def crear_mecanico(
    mecanico: MecanicoCreate,
    db: AsyncSession = Depends(obtener_bd),
    usuario: UsuarioModel = Depends(requerir_gerente),
):
    nuevo_mecanico = Mecanico(**mecanico.model_dump())
    db.add(nuevo_mecanico)
    await db.commit()
    await db.refresh(nuevo_mecanico)
    return nuevo_mecanico


@router.delete("/{mecanico_id}", status_code=status.HTTP_204_NO_CONTENT)
async def eliminar_mecanico(
    mecanico_id: int,
    db: AsyncSession = Depends(obtener_bd),
    usuario: UsuarioModel = Depends(requerir_gerente),
):
    resultado = await db.execute(select(Mecanico).where(Mecanico.id == mecanico_id))
    mecanico = resultado.scalar_one_or_none()
    if mecanico is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mecánico no encontrado")

    mecanico.activo = False
    await db.commit()

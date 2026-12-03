from pydantic import BaseModel, Field


class UsuarioCreate(BaseModel):
    email: str = Field(..., description="correo institucional")
    nombre: str
    password: str = Field(..., min_length=6)
    rol: str = Field(default="mecanico", pattern="^(gerente|mecanico)$")


class UsuarioResponse(BaseModel):
    id: int
    email: str
    nombre: str
    rol: str
    activo: bool

    model_config = {"from_attributes": True}

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
from fastapi import FastAPI
from contextlib import asynccontextmanager
from routers import auth, facturas, mecanicos, ordenes, repuestos
from core.config import settings
from core.database import engine, Base

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("conectando conl la bd  y creando las tablas...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    print("base de datos lista.")

    yield

    print("apagando el servidor y limpiendo recursos")

app= FastAPI(
    title=settings.PROJECT_NAME,
    description="sitema de triaje y facturacion",
    version="1.0",
    lifespan=lifespan
)

app.include_router(auth.router)
app.include_router(ordenes.router)
app.include_router(facturas.router)
app.include_router(mecanicos.router)
app.include_router(repuestos.router)

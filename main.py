import asyncio
from typing import AsyncGenerator

from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import Integer, String, Float, select
from sqlalchemy.orm import declarative_base, Mapped, mapped_column
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession,
)

app = FastAPI(title="Market-Place-Inc Monolito")

Base = declarative_base()

# Cambiar password si hace falta
DATABASE_URL = "mysql+aiomysql://root:password@localhost/monolito"

engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    pool_size=5,
    max_overflow=10,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Producto(Base):
    __tablename__ = "productos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nombre: Mapped[str] = mapped_column(String(100))
    precio: Mapped[float] = mapped_column(Float)
    stock: Mapped[int] = mapped_column(Integer)


class PedidoORM(Base):
    __tablename__ = "pedidos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    producto_id: Mapped[int] = mapped_column(Integer)
    cantidad: Mapped[int] = mapped_column(Integer)
    total: Mapped[float] = mapped_column(Float)


class CrearPedidoRequest(BaseModel):
    producto_id: int
    cantidad: int


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session


@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Producto))
        productos = result.scalars().all()

        if not productos:
            session.add_all(
                [
                    Producto(nombre="Notebook", precio=1200.0, stock=10),
                    Producto(nombre="Mouse", precio=25.0, stock=50),
                    Producto(nombre="Teclado", precio=80.0, stock=30),
                ]
            )
            await session.commit()


@app.get("/products")
async def listar_productos(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Producto))
    productos = result.scalars().all()

    return [
        {
            "id": p.id,
            "nombre": p.nombre,
            "precio": p.precio,
            "stock": p.stock,
        }
        for p in productos
    ]


@app.get("/products/{producto_id}")
async def obtener_producto(producto_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Producto).where(Producto.id == producto_id)
    )
    producto = result.scalar_one_or_none()

    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    return {
        "id": producto.id,
        "nombre": producto.nombre,
        "precio": producto.precio,
        "stock": producto.stock,
    }


@app.post("/orders", status_code=201)
async def crear_pedido(
    req: CrearPedidoRequest,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Producto).where(Producto.id == req.producto_id)
    )
    producto = result.scalar_one_or_none()

    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    if producto.stock < req.cantidad:
        raise HTTPException(status_code=400, detail="Stock insuficiente")

    # Simulación de pago lento
    # El objetivo es mostrar el problema del monolito, no resolverlo
    await asyncio.sleep(3)

    producto.stock -= req.cantidad

    pedido = PedidoORM(
        producto_id=req.producto_id,
        cantidad=req.cantidad,
        total=producto.precio * req.cantidad,
    )

    db.add(pedido)
    await db.commit()

    return {
        "mensaje": "Pedido creado",
        "producto_id": req.producto_id,
        "cantidad": req.cantidad,
        "total": producto.precio * req.cantidad,
    }


@app.get("/health")
async def health():
    return {"status": "ok"}
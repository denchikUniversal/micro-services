from contextlib import asynccontextmanager
from typing import Any

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import select
from sqlalchemy.orm import Session

# from app.router import api_router
from app.config import get_settings
from app.models import Product, Base
from app.schemas import ProductCreate, ProductRead

from app.database import engine, get_db

@asynccontextmanager
async def lifespan(_: FastAPI):
    # all models have to be imported before the start
    from app.models import Product
    Base.metadata.create_all(bind=engine)
    yield

settings = get_settings()
app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True
)


app.get("/products", response_model=list[ProductRead])
def get_products(db: Session = Depends(get_db)):
    query = select(Product).order_by(Product.name)

    return list[Any](db.scalars(query).all())


app.get("/products/{product_id}", response_model=ProductRead)
def get_product(product_id: str, db: Session = Depends(get_db)):
    product = db.get(Product, product_id)

    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    return product


app.post("/products", response_model=ProductCreate, status_code=201)
def create_product(payload: ProductCreate, db: Session = Depends(get_db)):
    product = Product(**payload.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product
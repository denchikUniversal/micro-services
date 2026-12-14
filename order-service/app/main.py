from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI

from app.models import Base
from app.schemas import OrderCreateSchema, OrderReadSchema
from app.service import OrderService

from app.database import engine, get_db

@asynccontextmanager
async def lifespan(_: FastAPI):
    # all models have to be imported before the start
    from app.models import OrderItemORM, OrderORM
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(lifespan=lifespan)


app.get("/orders/{order_id}", response_model=OrderReadSchema)
def get_order(
        order_id: str, 
        order_service: OrderService = Depends(get_order_service),
        ):
    return order_service.get(order_id)


app.post("/orders", response_model=OrderCreateSchema)
def create_order(
        payload: OrderCreateSchema, 
        order_service: OrderService = Depends(get_order_service),
        ):
    return order_service.create(payload)

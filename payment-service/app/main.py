import asyncio
from contextlib import asynccontextmanager
from datetime import time

from fastapi import Depends, FastAPI

from app.models import Base
from app.schemas import PaymentCreateSchema, PaymentReadSchema
from app.service import PaymentService

from app.database import engine
from app.dependencies import get_payment_service

@asynccontextmanager
async def lifespan(_: FastAPI):
    # all models have to be imported before the start
    from app.models import PaymentORM
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(lifespan=lifespan)


app.get("/payments/{payment_id}", response_model=PaymentReadSchema)
async def get_payment(
        payment_id: str, 
        payment_service: PaymentService = Depends(get_payment_service),
    ):
    return await payment_service.get(payment_id)


app.post("/payments", response_model=PaymentCreateSchema)
async def create_Payment(
        payload: PaymentCreateSchema, 
        payment_service: PaymentService = Depends(get_payment_service),
    ):
    payment = await payment_service.create(payload)

    time.sleep(3)

    publish_success_payment()

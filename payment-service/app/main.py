from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Request
from app.config import settings
from app.models import Base
from app.schemas import PaymentCreateSchema, PaymentReadSchema
from app.service import PaymentService

from app.database import engine
from app.dependencies import get_payment_service
from app.rabbitmq import declare_payment_exchange, connect_rabbitmq

@asynccontextmanager
async def lifespan(app: FastAPI):
    # all models have to be imported before the start
    # from app.models import PaymentORM

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    connection = await connect_rabbitmq(settings.rabbitmq_url)
    channel = await connection.channel()
    app.state.payment_exchange =  await declare_payment_exchange(channel, settings.payment_exchange_name)

    yield

app = FastAPI(lifespan=lifespan)


app.get("/payments/{payment_id}", response_model=PaymentReadSchema)
async def get_payment(
        payment_id: str, 
        payment_service: PaymentService = Depends(get_payment_service),
    ):
    return await payment_service.get(payment_id)


app.post("/payments", response_model=PaymentReadSchema)
async def create_Payment(
        request: Request,
        payload: PaymentCreateSchema, 
        payment_service: PaymentService = Depends(get_payment_service),
    ):
    payment = await payment_service.create(payload)

    await payment_service.complete_payment(
        payment, 
        order_id=payload.order_id,
        user_id=payload.user_id,
        amount=payload.amount,
        exchange= request.app.state.payment_exchange
    )

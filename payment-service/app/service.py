import asyncio
from uuid import uuid4

from .config import settings
from sqlalchemy.ext.asyncio import AsyncSession
from .models import PaymentModel
from .schemas import PaymentReadSchema, PaymentCreateSchema
from .rabbitmq import event_publish_json
from aio_pika.abc import AbstractExchange

class PaymentService:
    def __init__(self, session: AsyncSession):
        self.session = session


    async def create(self, payment_data: PaymentCreateSchema) -> PaymentReadSchema:
        payment = PaymentModel(
            order_id=payment_data.order_id,
            status="created",
            amount=payment_data.amount
        )

        self.session.add(payment)
        await self.session.commit()
        return PaymentReadSchema.model_validate(payment)


    async def get(self, payment_id: str):
        payment = await self.session.get(payment, payment_id)
        return payment


    async def complete_payment(
        self, 
        payment: PaymentModel,
        order_id: str,
        user_id: str,
        amount: int,
        exchange: AbstractExchange
    ):
        await asyncio.sleep(3)

        payment.status = "succeeded"
        await self.session.commit()

        event = {
            "event_id": str(uuid4()), 
            "order_id": order_id,
            "user_id": user_id,
            "status": "succeeded",
            "amount": amount,
        }

        await event_publish_json(exchange, settings.payment_succeeded_routing_key, data=event)
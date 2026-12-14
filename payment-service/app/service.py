from sqlalchemy.ext.asyncio import AsyncSession
from models import PaymentModel
from schemas import PaymentReadSchema, PaymentCreateSchema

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
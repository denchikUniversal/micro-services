from sqlalchemy.orm import Session
from .models import OrderModel, OrderItemModel
from .schemas import OrderCreateSchema, OrderReadSchema
from .api_clients.catalog_client import CatalogClient
from .api_clients.payment_client import PaymentClient

class OrderService:
    def __init__(
            self, 
            session: Session, 
            catalog_client: CatalogClient, 
            payment_client: PaymentClient
        ):
        self.session = session
        self.catalog_client = catalog_client
        self.payment_client = payment_client


    def create(self, order_data: OrderCreateSchema) -> OrderReadSchema:
        products = []
        for item in order_data.items:
            product = self.catalog_client.get_product(item.product_id)
            products.append({
                "product_id": product["id"],
                "quantity": product.quantity,
                "product_name": product["name"],
                "unit_price": product["price"]
            })

        total_amount = sum([(product["unit_price"] * product["quantity"]) for product in products])

        order = OrderModel(
            user_id=order_data.user_id,
            status="created",
            total_amount=total_amount
        )

        self.session.add(order)
        self.session.flush()

        order.items = [OrderItemModel(order_id=order.id, **product) for product in products]
        self.session.commit()

        self.payment_client.create_payment(
            order_id=order.id, 
            user_id=order.user_id, 
            amount=total_amount
        )

        return OrderReadSchema.model_validate(OrderModel)


    def get(self, order_id: str):
        order = self.session.get(OrderModel, order_id)
        return order
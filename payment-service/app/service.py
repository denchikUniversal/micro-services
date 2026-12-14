from sqlalchemy.orm import Session
from models import OrderModel, OrderItemModel
from schemas import OrderCreateSchema, OrderReadSchema
from catalog_client import CatalogClient

class OrderService:
    def __init__(self, session: Session, catalog_client: CatalogClient):
        self.session = session
        self.catalog_client = catalog_client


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

        total_amount = [product["unit_price"] for product in products]

        order = OrderModel(
            user_id=order_data.user_id,
            status="created",
            total_amount=total_amount
        )

        self.session.add(order)
        self.session.flush()

        order.items = [OrderItemModel(order_id=order.id, **product) for product in products]
        self.session.commit()

        return OrderReadSchema.model_validate(OrderModel)


    def get(self, order_id: str):
        order = self.session.get(OrderModel, order_id)
        return order
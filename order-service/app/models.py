
from datetime import datetime
from uuid import uuid4
from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, DeclarativeBase, mapped_column, relationship

class Base(DeclarativeBase):
    id: Mapped[str] = mapped_column(
        String,
        primary_key=True,
        default=lambda: str(uuid4())
    )


class OrderModel(Base):
    __tablename__ = "orders"

    user_id: Mapped[int]
    status: Mapped[str] = mapped_column(default="created")
    total_amount: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    items: Mapped[list[OrderItemModel]] = relationship("OrderItem", back_populates="order")


class OrderItemModel(Base):
    __tablename__ = "order_items"

    order_id: Mapped[str] = mapped_column(ForeignKey("orders.id"), index=True)
    product_id: Mapped[str]
    product_name: Mapped[str]
    quantity: Mapped[int]
    unit_price: Mapped[int]
    order: Mapped[OrderModel] = relationship("Order", back_populates="items")
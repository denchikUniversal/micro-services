from fastapi import Depends
from sqlalchemy.orm import Session

from app.service import PaymentService
from app.database import get_db

def get_payment_service(
        db: Session = Depends(get_db)
    ):
    return PaymentService(db)
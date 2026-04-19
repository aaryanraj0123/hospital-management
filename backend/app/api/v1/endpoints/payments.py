from typing import Annotated
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies.auth import CurrentUser, require_admin
from app.dependencies.db import get_db
from app.models.payment import Payment
from app.schemas.payment import PaymentInitiate, PaymentResponse
from app.services.payment_service import PaymentService
from app.core.exceptions import NotFoundException

router = APIRouter(prefix="/payments", tags=["Payments"])

@router.post("/", response_model=PaymentResponse, status_code=201)
async def initiate(data: PaymentInitiate, current_user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)]):
    return await PaymentService(db).initiate(current_user, data)

@router.get("/{payment_id}", response_model=PaymentResponse)
async def get_payment(payment_id: str, db: Annotated[AsyncSession, Depends(get_db)], current_user: CurrentUser):
    res = await db.execute(select(Payment).where(Payment.id == payment_id))
    p = res.scalar_one_or_none()
    if not p: raise NotFoundException("Payment not found")
    return PaymentResponse.model_validate(p)

@router.post("/{payment_id}/confirm", response_model=PaymentResponse)
async def process_payment(payment_id: str, current_user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)]):
    return await PaymentService(db).process(current_user, payment_id)

@router.post("/{payment_id}/refund", response_model=PaymentResponse, dependencies=[require_admin])
async def refund(payment_id: str, current_user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)]):
    return await PaymentService(db).refund(current_user, payment_id)

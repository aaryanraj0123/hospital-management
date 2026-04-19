from typing import Annotated
from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies.auth import CurrentUser
from app.dependencies.db import get_db
from app.schemas.auth import TokenWithUser, UserRegister, UserResponse
from app.services.auth_service import AuthService
from pydantic import EmailStr
from app.schemas.common import AppSchema

router = APIRouter(prefix="/auth", tags=["Auth"])

class LoginReq(AppSchema):
    email: EmailStr
    password: str

@router.post("/register", response_model=UserResponse, status_code=201)
async def register(data: UserRegister, request: Request, db: Annotated[AsyncSession, Depends(get_db)]):
    return await AuthService(db, ip=request.client.host if request.client else None,
                              ua=request.headers.get("user-agent")).register(data)

@router.post("/login", response_model=TokenWithUser)
async def login(data: LoginReq, request: Request, db: Annotated[AsyncSession, Depends(get_db)]):
    return await AuthService(db, ip=request.client.host if request.client else None,
                              ua=request.headers.get("user-agent")).login(data.email, data.password)

@router.get("/me", response_model=UserResponse)
async def me(current_user: CurrentUser) -> UserResponse:
    return UserResponse.model_validate(current_user)

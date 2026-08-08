from fastapi import APIRouter, Depends
from app.models.user import User
from app.schemas.user import UserResponse
from app.api.v1.endpoints.auth import get_current_user

router = APIRouter()

@router.get("/profile", response_model=UserResponse)
async def get_user_profile(current_user: User = Depends(get_current_user)):
    return current_user

@router.get("/credits")
async def get_user_credits(current_user: User = Depends(get_current_user)):
    return {
        "user_id": current_user.id,
        "credit_balance": current_user.credit_balance
    }

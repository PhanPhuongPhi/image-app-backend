from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.models.user import User
from app.schemas.user import UserResponse, CreditUpdateRequest
from app.api.v1.endpoints.auth import get_current_user

router = APIRouter()

def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Chỉ tài khoản Administrator mới có quyền thực hiện thao tác này"
        )
    return current_user

@router.get("/users", response_model=List[UserResponse])
async def admin_list_users(
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(User).order_by(User.created_at.desc()))
    users = result.scalars().all()
    return users

@router.put("/users/{user_id}/credits", response_model=UserResponse)
async def admin_update_user_credits(
    user_id: str,
    req: CreditUpdateRequest,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    target_user = await db.get(User, user_id)
    if not target_user:
        raise HTTPException(status_code=404, detail="Không tìm thấy người dùng")

    target_user.credit_balance += req.credit_change
    if target_user.credit_balance < 0:
        target_user.credit_balance = 0

    await db.commit()
    return target_user

@router.delete("/users/{user_id}")
async def admin_delete_user(
    user_id: str,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="Admin không thể tự xóa tài khoản của chính mình")

    target_user = await db.get(User, user_id)
    if not target_user:
        raise HTTPException(status_code=404, detail="Không tìm thấy người dùng")

    await db.delete(target_user)
    await db.commit()
    return {"message": f"Đã xóa thành công tài khoản {target_user.email}"}

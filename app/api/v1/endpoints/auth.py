from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.security import verify_password, get_password_hash, create_access_token, decode_token
from app.models.user import User
from app.models.otp import OTP
from app.schemas.auth import RegisterRequest, VerifyOTPRequest, LoginRequest, TokenResponse, MessageResponse
from app.schemas.user import UserResponse
from app.services.email_service import email_service

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)) -> User:
    payload = decode_token(token)
    if not payload or "sub" not in payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token không hợp lệ hoặc đã hết hạn",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user_id = payload["sub"]
    user = await db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Người dùng không tồn tại")
    return user

@router.post("/register", response_model=MessageResponse)
async def register(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == req.email))
    existing_user = result.scalars().first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email này đã được sử dụng")

    new_user = User(
        email=req.email,
        password_hash=get_password_hash(req.password),
        email_verified=False
    )
    db.add(new_user)
    await db.flush()

    # Generate OTP
    otp_code = email_service.generate_otp()
    otp_entry = OTP(
        email=req.email,
        otp_code=otp_code,
        expires_at=datetime.utcnow() + timedelta(minutes=5)
    )
    db.add(otp_entry)
    await db.commit()

    # Send OTP Email
    await email_service.send_otp_email(req.email, otp_code)

    return {"message": "Đăng ký thành công. Vui lòng kiểm tra email để lấy mã OTP xác thực."}

@router.post("/verify-otp", response_model=TokenResponse)
async def verify_otp(req: VerifyOTPRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(OTP).where(
            OTP.email == req.email,
            OTP.otp_code == req.otp_code,
            OTP.is_used == False
        ).order_by(OTP.created_at.desc())
    )
    otp_entry = result.scalars().first()

    if not otp_entry:
        raise HTTPException(status_code=400, detail="Mã OTP không đúng hoặc không tồn tại")

    if datetime.utcnow() > otp_entry.expires_at:
        raise HTTPException(status_code=400, detail="Mã OTP đã hết hạn")

    otp_entry.is_used = True

    # Mark user email as verified
    user_result = await db.execute(select(User).where(User.email == req.email))
    user = user_result.scalars().first()
    if user:
        user.email_verified = True

    await db.commit()

    token = create_access_token(subject=user.id)
    return {
        "access_token": token,
        "token_type": "bearer",
        "email_verified": user.email_verified,
        "role": user.role
    }

@router.post("/login", response_model=TokenResponse)
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == req.email))
    user = result.scalars().first()

    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email hoặc mật khẩu không chính xác"
        )

    if not user.email_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tài khoản chưa được xác thực email. Vui lòng xác thực trước khi đăng nhập."
        )

    token = create_access_token(subject=user.id)
    return {
        "access_token": token,
        "token_type": "bearer",
        "email_verified": user.email_verified,
        "role": user.role
    }

@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user

from datetime import datetime
from pydantic import BaseModel, EmailStr

class UserResponse(BaseModel):
    id: str
    email: EmailStr
    role: str
    email_verified: bool
    credit_balance: int
    created_at: datetime

    class Config:
        from_attributes = True

class CreditUpdateRequest(BaseModel):
    credit_change: int # Positive to add, negative to deduct

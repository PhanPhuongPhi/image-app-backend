from fastapi import APIRouter
from app.api.v1.endpoints import auth, users, styles, videos, admin

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(styles.router, prefix="/styles", tags=["Video Styles"])
api_router.include_router(videos.router, prefix="/videos", tags=["Image To Video"])
api_router.include_router(admin.router, prefix="/admin", tags=["Admin Dashboard"])

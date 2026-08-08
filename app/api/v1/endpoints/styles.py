from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.models.video_style import VideoStyle
from app.schemas.style import VideoStyleResponse

router = APIRouter()

@router.get("/", response_model=List[VideoStyleResponse])
async def list_video_styles(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(VideoStyle))
    styles = result.scalars().all()
    return styles

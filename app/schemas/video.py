from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel

class VideoJobStatusResponse(BaseModel):
    job_id: str
    status: str # PENDING, PROCESSING, COMPLETED, FAILED
    video_url: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class VideoDetailResponse(BaseModel):
    id: str
    user_id: str
    style_id: str
    image_url: str
    prompt: str
    status: str
    video_url: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class VideoHistoryPaginatedResponse(BaseModel):
    total: int
    page: int
    limit: int
    items: List[VideoDetailResponse]

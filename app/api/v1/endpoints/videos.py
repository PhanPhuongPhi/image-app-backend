from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.core.database import get_db, AsyncSessionLocal
from app.models.user import User
from app.models.video import Video
from app.models.video_style import VideoStyle
from app.schemas.video import VideoJobStatusResponse, VideoDetailResponse, VideoHistoryPaginatedResponse
from app.api.v1.endpoints.auth import get_current_user
from app.services.storage_service import storage_service
from app.services.ai_video_service import ai_video_service

router = APIRouter()

@router.post("/generate", response_model=VideoJobStatusResponse, status_code=status.HTTP_202_ACCEPTED)
async def generate_video(
    background_tasks: BackgroundTasks,
    image: UploadFile = File(...),
    prompt: str = Form(...),
    style_id: str = Form(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # 1. Check Credit Balance
    if current_user.credit_balance <= 0:
        raise HTTPException(
            status_code=400,
            detail="Tài khoản của bạn đã hết credit. Vui lòng nạp thêm credit để tiếp tục."
        )

    # 2. Check Style Existence
    style = await db.get(VideoStyle, style_id)
    if not style:
        raise HTTPException(status_code=404, detail="Phong cách video không hợp lệ")

    # 3. Upload Image to Storage (Azure or Local)
    image_url = await storage_service.upload_file(image)

    # 4. Deduct Credit
    current_user.credit_balance -= 1

    # 5. Create Video Job Record
    new_video = Video(
        user_id=current_user.id,
        style_id=style.id,
        image_url=image_url,
        prompt=prompt,
        status="PROCESSING"
    )
    db.add(new_video)
    await db.commit()

    # 6. Dispatch Background Task to call AI API & update status
    background_tasks.add_task(
        ai_video_service.process_background_video_generation,
        new_video.id,
        AsyncSessionLocal
    )

    return new_video

@router.get("/status/{job_id}", response_model=VideoJobStatusResponse)
async def get_video_job_status(
    job_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    video = await db.get(Video, job_id)
    if not video:
        raise HTTPException(status_code=404, detail="Không tìm thấy công việc tạo video")

    if video.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Bạn không có quyền xem thông tin công việc này")

    return video

@router.get("/history", response_model=VideoHistoryPaginatedResponse)
async def get_video_history(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    offset = (page - 1) * limit

    # Count total
    count_query = select(func.count()).select_from(Video).where(Video.user_id == current_user.id)
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # Fetch paginated items
    items_query = (
        select(Video)
        .where(Video.user_id == current_user.id)
        .order_by(Video.created_at.desc())
        .offset(offset)
        .limit(limit)
    )
    result = await db.execute(items_query)
    videos = result.scalars().all()

    return {
        "total": total,
        "page": page,
        "limit": limit,
        "items": videos
    }

@router.delete("/{video_id}")
async def delete_video(
    video_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    video = await db.get(Video, video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Không tìm thấy video")

    if video.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Bạn không có quyền xóa video này")

    # Delete storage files
    await storage_service.delete_file(video.image_url)
    if video.video_url:
        await storage_service.delete_file(video.video_url)

    await db.delete(video)
    await db.commit()

    return {"message": "Đã xóa video thành công"}

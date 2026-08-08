import asyncio
import httpx
from app.core.config import settings

class AIVideoService:
    def __init__(self):
        self.api_key = settings.AI_VIDEO_API_KEY
        self.api_url = settings.AI_VIDEO_API_URL

    async def submit_video_job(self, image_url: str, prompt: str, style_name: str) -> dict:
        """
        Submits job to 3rd party AI Video API.
        Returns external job response.
        """
        if self.api_key and self.api_key != "mock_key":
            try:
                async with httpx.AsyncClient(timeout=30.0) as client:
                    response = await client.post(
                        self.api_url,
                        headers={"Authorization": f"Bearer {self.api_key}"},
                        json={
                            "image_url": image_url,
                            "prompt": f"{style_name}: {prompt}"
                        }
                    )
                    if response.status_code in [200, 201, 202]:
                        return response.json()
            except Exception as e:
                print(f"Error calling AI API: {e}")

        # Default Mock Response
        return {"external_job_id": "mock_task_123", "status": "processing"}

    async def process_background_video_generation(self, video_id: str, db_session_factory):
        """
        Background worker simulating AI Video generation progress and updating database.
        """
        await asyncio.sleep(8) # Simulate AI render time (8s)

        from app.models.video import Video
        from app.models.user import User

        async with db_session_factory() as session:
            try:
                video = await session.get(Video, video_id)
                if video and video.status == "PROCESSING":
                    # Mark as COMPLETED and attach sample video
                    video.status = "COMPLETED"
                    video.video_url = "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4"
                    await session.commit()
                    print(f"✅ Video generation completed for Video ID: {video_id}")
            except Exception as e:
                print(f"❌ Video generation failed for ID {video_id}: {e}")
                video = await session.get(Video, video_id)
                if video:
                    video.status = "FAILED"
                    video.error_message = str(e)
                    # Refund credit to user
                    user = await session.get(User, video.user_id)
                    if user:
                        user.credit_balance += 1
                    await session.commit()

ai_video_service = AIVideoService()

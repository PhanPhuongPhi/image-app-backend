from typing import Optional
from pydantic import BaseModel

class VideoStyleResponse(BaseModel):
    id: str
    name: str
    prompt_template: str
    preview_image_url: Optional[str] = None

    class Config:
        from_attributes = True

import uuid
from sqlalchemy import Column, String
from sqlalchemy.orm import relationship
from app.core.database import Base

class VideoStyle(Base):
    __tablename__ = "video_styles"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False, unique=True)
    prompt_template = Column(String, nullable=False)
    preview_image_url = Column(String, nullable=True)

    videos = relationship("Video", back_populates="style")

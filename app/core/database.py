from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from app.core.config import settings

DATABASE_URL = settings.get_database_url()

engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    future=True
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

Base = declarative_base()

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

async def init_db():
    from app.models.user import User
    from app.models.otp import OTP
    from app.models.video_style import VideoStyle
    from app.models.video import Video
    from app.core.security import get_password_hash

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Seed default Video Styles and Admin User if DB is empty
    async with AsyncSessionLocal() as session:
        from sqlalchemy import select
        result = await session.execute(select(VideoStyle))
        styles = result.scalars().all()
        if not styles:
            default_styles = [
                VideoStyle(id="style_anime", name="Anime", prompt_template="anime style, 2d animation, vibrant colors, Studio Ghibli inspired"),
                VideoStyle(id="style_cinematic", name="Cinematic", prompt_template="cinematic lighting, photorealistic 8k, movie scene, shallow depth of field"),
                VideoStyle(id="style_cyberpunk", name="Cyberpunk", prompt_template="cyberpunk theme, neon lights, futuristic city background, highly detailed"),
                VideoStyle(id="style_3d", name="3D Render", prompt_template="3d Pixar style animation, smooth rendering, bright atmosphere")
            ]
            session.add_all(default_styles)
            await session.commit()

        # Seed default Admin User
        admin_check = await session.execute(select(User).where(User.role == "ADMIN"))
        admin_user = admin_check.scalars().first()
        if not admin_user:
            default_admin = User(
                email="admin@itvapp.com",
                password_hash=get_password_hash("admin123"),
                role="ADMIN",
                email_verified=True,
                credit_balance=9999
            )
            session.add(default_admin)
            await session.commit()

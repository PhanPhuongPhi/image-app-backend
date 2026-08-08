import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.core.database import init_db
from app.api.v1.api import api_router

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS Middleware for Android App & Web Frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow Kotlin Mobile App, Emulators, Web Dashboards
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure local media directory exists and mount for serving static media files
media_dir = "media"
if not os.path.exists(media_dir):
    os.makedirs(media_dir, exist_ok=True)

app.mount("/media", StaticFiles(directory=media_dir), name="media")

# Register API v1 Routers
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.on_event("startup")
async def on_startup():
    print("🚀 Initializing Database tables and seeding default data...")
    try:
        await init_db()
        print("✅ Database ready!")
    except Exception as e:
        print(f"⚠️ Note on Database startup: {e}")

@app.get("/", tags=["Health Check"])
async def root():
    return {
        "status": "online",
        "app_name": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "docs_url": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)

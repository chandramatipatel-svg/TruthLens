from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.router import api_router
from app.core.config import settings
from app.database.init_db import init_database

app = FastAPI(
    title=settings.APP_NAME + " API",
    description="An Evidence-Grounded AI Response Verification System",
    version=settings.APP_VERSION,
    debug=settings.DEBUG
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://truthlens-web-drab.vercel.app",
        *[
            origin.strip()
            for origin in settings.CORS_ORIGINS.split(",")
            if origin.strip()
        ],
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Welcome to TruthLens!",
        "status": "Backend is running successfully",
        "version": settings.APP_VERSION
    }


@app.on_event("startup")
def initialize_database():
    init_database()


app.include_router(api_router)

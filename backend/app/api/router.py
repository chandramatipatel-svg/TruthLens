from fastapi import APIRouter

from app.api.endpoints import health, documents, verification

api_router = APIRouter()

api_router.include_router(health.router, tags=["Health"])
api_router.include_router(
    documents.router,
    prefix="/documents",
    tags=["Documents"]
)
api_router.include_router(
    verification.router,
    prefix="/verification",
    tags=["Verification"]
)

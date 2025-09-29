"""API v1 router configuration."""

from fastapi import APIRouter

from src.api.v1.endpoints import customers, data, models, recommendations

api_router = APIRouter()

# Include endpoint routers
api_router.include_router(customers.router, prefix="/customers", tags=["customers"])
api_router.include_router(recommendations.router, prefix="/recommendations", tags=["recommendations"])
api_router.include_router(models.router, prefix="/models", tags=["models"])
api_router.include_router(data.router, prefix="/data", tags=["data"])
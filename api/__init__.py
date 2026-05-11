from fastapi import APIRouter

from api.schema_routes import router as schema_router
from api.static_routes import router as static_router

main_router = APIRouter()
main_router.include_router(schema_router, tags=["schema"])
main_router.include_router(static_router, tags=["static"])

__all__ = [
    "main_router",
]

"""API routes package"""
from fastapi import APIRouter
from app.api.projects_module import router as projects_router
from app.api.skills import router as skills_router
from app.api.chat import router as chat_router
from app.api.search import router as search_router
from app.api.auth import router as auth_router
from app.api.user import router as user_router

api_router = APIRouter()

api_router.include_router(projects_router)
api_router.include_router(skills_router)
api_router.include_router(chat_router)
api_router.include_router(search_router)
api_router.include_router(auth_router)
api_router.include_router(user_router)

from app.api.models import router as models_router
api_router.include_router(models_router)

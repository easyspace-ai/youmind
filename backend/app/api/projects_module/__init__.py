from fastapi import APIRouter
from .sessions import router as sessions_router
from .links import router as links_router
from .messages import router as messages_router

# The main router mounted to app
router = APIRouter()

router.include_router(sessions_router, prefix="/projects", tags=["projects"])
router.include_router(links_router, prefix="/projects", tags=["projects", "resources"])
router.include_router(messages_router, prefix="/projects", tags=["projects", "messages"])

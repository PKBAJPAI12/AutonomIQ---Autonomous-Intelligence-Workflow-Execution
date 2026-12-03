import logging
from fastapi import FastAPI
from backend.app.core.config import settings
from backend.app.core.logging import setup_logging
from backend.app.api.v1.chat import router as chat_router

setup_logging(settings.LOG_LEVEL)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    description="Autonomous-Intelligence-Workflow-Execution",
    version=settings.APP_VERSION,
    debug=settings.DEBUG
)
app.include_router(
    chat_router,
    prefix="/api/v1/chat",
)
@app.get("/health", tags=["Health Check"])
def health_check():
    logger.info("Health check endpoint called")
    return {
        "status": "ok",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION
    }
from fastapi import APIRouter
from app.config import settings

router = APIRouter(tags=["Health"])


@router.get("/", name="Health Check")
async def root():
    """
    API Health Check
    
    Returns basic API status and available endpoints
    """
    return {
        "status": "online",
        "title": settings.API_TITLE,
        "version": settings.API_VERSION,
        "message": "Face Recognition API is running",
        "endpoints": {
            "health": "GET /",
            "create_member": "POST /members/create",
            "get_members": "GET /members",
            "detect_person": "POST /detections/detect",
            "get_present_persons": "GET /detections/present",
            "get_person_detections": "GET /detections/{name}",
            "api_docs": "/docs",
            "redoc_docs": "/redoc"
        }
    }


@router.get("/health", name="Server Status")
async def health_check():
    """
    Detailed health check
    
    Returns API and database connection status
    """
    from app.models.database import database
    
    return {
        "status": "healthy",
        "api": "running",
        "mongodb": "connected" if database.is_connected() else "disconnected"
    }

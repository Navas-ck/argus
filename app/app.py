from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.models.database import database
from app.api.endpoints import health, members, detections
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    """Create and configure FastAPI application"""
    
    app = FastAPI(
        title=settings.API_TITLE,
        version=settings.API_VERSION,
        description="Face detection and member management system with MongoDB integration"
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Connect to MongoDB on startup
    @app.on_event("startup")
    async def startup_event():
        """Initialize database connection on startup"""
        database.connect_db()
    
    # Disconnect from MongoDB on shutdown
    @app.on_event("shutdown")
    async def shutdown_event():
        """Close database connection on shutdown"""
        database.disconnect_db()
    
    # Include routers
    app.include_router(health.router)
    app.include_router(members.router)
    app.include_router(detections.router)
    
    @app.get("/", include_in_schema=False)
    async def root():
        """Redirect root to API documentation"""
        return RedirectResponse(url="/docs")
    
    logger.info(f"✓ {settings.API_TITLE} v{settings.API_VERSION} initialized")
    
    return app


# Create app instance
app = create_app()

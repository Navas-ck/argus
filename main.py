#!/usr/bin/env python
"""
Argus Member Detection API
Main entry point for the FastAPI application
"""

import uvicorn
from app.app import app
from app.config import settings


if __name__ == "__main__":
    uvicorn.run(
        "app.app:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG,
        log_level="info"
    )

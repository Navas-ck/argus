import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Application Settings"""
    
    # API
    API_TITLE = "Face Recognition API"
    API_VERSION = "1.0.0"
    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("API_PORT", 8000))
    DEBUG = os.getenv("DEBUG", "False") == "True"
    
    # MongoDB
    MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    DATABASE_NAME = os.getenv("DATABASE_NAME", "face_recognition")
    DETECTION_COLLECTION = os.getenv("DETECTION_COLLECTION", "detections")
    
    # Storage
    DATASET_DIR = os.getenv("DATASET_DIR", "dataset")
    ALLOWED_EXTENSIONS = [".jpg", ".jpeg", ".png"]
    
    # Constraints
    CONFIDENCE_MIN = 0.0
    CONFIDENCE_MAX = 1.0


settings = Settings()

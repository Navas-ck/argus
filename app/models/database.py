from pymongo import MongoClient
from typing import Optional
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class MongoDB:
    """MongoDB connection and operations handler"""
    
    client: Optional[MongoClient] = None
    db = None
    detections_collection = None
    
    @classmethod
    def connect_db(cls):
        """Connect to MongoDB"""
        try:
            cls.client = MongoClient(settings.MONGODB_URI, serverSelectionTimeoutMS=5000)
            # Test connection
            cls.client.admin.command('ping')
            cls.db = cls.client[settings.DATABASE_NAME]
            cls.detections_collection = cls.db[settings.DETECTION_COLLECTION]
            logger.info("✓ MongoDB Connected Successfully")
            return True
        except Exception as e:
            logger.warning(f"⚠ MongoDB Connection Failed: {e}")
            logger.warning("Running without MongoDB. Install and start MongoDB to enable detection storage.")
            cls.client = None
            cls.db = None
            cls.detections_collection = None
            return False
    
    @classmethod
    def disconnect_db(cls):
        """Disconnect from MongoDB"""
        if cls.client:
            cls.client.close()
            logger.info("MongoDB disconnected")
    
    @classmethod
    def is_connected(cls) -> bool:
        """Check if MongoDB is connected"""
        return cls.detections_collection is not None
    
    @classmethod
    def get_detections_collection(cls):
        """Get detections collection"""
        return cls.detections_collection
    
    @classmethod
    def get_db(cls):
        """Get database instance"""
        return cls.db


# Global database instance
database = MongoDB()

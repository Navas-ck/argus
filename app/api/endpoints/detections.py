from fastapi import APIRouter, Form
from fastapi.responses import JSONResponse
from app.api.schemas.detection import (
    DetectionCreateRequest,
    DetectionResponse,
    PresentPersonsResponse
)
from app.models.database import database
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/detections", tags=["Detections"])


@router.post("/detect", status_code=201, response_model=DetectionResponse, name="Detect Person")
async def detect_person(
    name: str = Form(...),
    confidence: float = Form(...),
    timestamp: str = Form(None),
    location: str = Form("CCTV")
):
    """
    Record a person detection from CCTV camera
    
    Stores detection data in MongoDB for tracking
    
    Args:
        name: Detected person's name
        confidence: Detection confidence (0-1)
        timestamp: Detection timestamp (auto-generated if not provided)
        location: CCTV camera location name
    
    Returns:
        Detection record with MongoDB ID
    """
    try:
        if not database.is_connected():
            return JSONResponse(
                status_code=503,
                content={"error": "MongoDB not connected. Cannot store detections."}
            )
        
        # Validate confidence
        if not (0 <= confidence <= 1):
            return JSONResponse(
                status_code=400,
                content={"error": "Confidence score must be between 0 and 1"}
            )
        
        # Create detection record
        detection_record = {
            "name": name,
            "confidence": confidence,
            "timestamp": timestamp or datetime.utcnow().isoformat(),
            "location": location,
            "created_at": datetime.utcnow()
        }
        
        # Insert into MongoDB
        collection = database.get_detections_collection()
        result = collection.insert_one(detection_record)
        
        logger.info(f"Detection recorded for {name} at {location}")
        
        return DetectionResponse(
            status="success",
            message=f"Detection recorded for '{name}'",
            detection_id=str(result.inserted_id),
            detection_record={
                "name": name,
                "confidence": confidence,
                "timestamp": detection_record["timestamp"],
                "location": location
            }
        )
    
    except Exception as e:
        logger.error(f"Error recording detection: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": f"Failed to record detection: {str(e)}"}
        )


@router.get("/present", response_model=PresentPersonsResponse, name="Get Present Persons")
async def get_present_persons():
    """
    Get list of all currently detected persons
    
    Retrieves unique persons with their latest detection
    
    Returns:
        List of detected persons with latest detection info
    """
    try:
        if not database.is_connected():
            return JSONResponse(
                status_code=503,
                content={"error": "MongoDB not connected. Cannot retrieve detections."}
            )
        
        collection = database.get_detections_collection()
        
        # Aggregation pipeline
        pipeline = [
            {"$sort": {"created_at": -1}},
            {
                "$group": {
                    "_id": "$name",
                    "latest_detection": {"$first": "$$ROOT"},
                    "detection_count": {"$sum": 1}
                }
            },
            {"$sort": {"latest_detection.created_at": -1}}
        ]
        
        results = list(collection.aggregate(pipeline))
        
        # Format results
        persons = []
        for result in results:
            detection = result["latest_detection"]
            persons.append({
                "name": result["_id"],
                "latest_detection": {
                    "name": detection.get("name"),
                    "timestamp": detection.get("timestamp"),
                    "confidence": detection.get("confidence"),
                    "location": detection.get("location")
                },
                "total_detections": result["detection_count"]
            })
        
        logger.info(f"Retrieved {len(persons)} unique detected persons")
        
        return PresentPersonsResponse(
            status="success",
            total_persons=len(persons),
            present_persons=persons
        )
    
    except Exception as e:
        logger.error(f"Error getting present persons: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": f"Failed to retrieve present persons: {str(e)}"}
        )

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class DetectionCreateRequest(BaseModel):
    """Schema for creating a detection record"""
    name: str = Field(..., min_length=1, max_length=100, description="Detected person's name")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Detection confidence score (0-1)")
    timestamp: Optional[str] = Field(None, description="Detection timestamp (ISO format)")
    location: str = Field("CCTV", max_length=100, description="Detection location/camera name")


class DetectionRecord(BaseModel):
    """Schema for detection record in response"""
    name: str
    confidence: float
    timestamp: str
    location: str


class DetectionResponse(BaseModel):
    """Schema for create detection response"""
    status: str
    message: str
    detection_id: str
    detection_record: DetectionRecord


class PersonDetection(BaseModel):
    """Schema for individual person in present persons list"""
    name: str
    latest_detection: DetectionRecord
    total_detections: int


class PresentPersonsResponse(BaseModel):
    """Schema for present persons response"""
    status: str
    total_persons: int
    present_persons: list[PersonDetection]


class DetectionHistoryItem(BaseModel):
    """Schema for single detection in history"""
    id: str = Field(..., alias="_id")
    name: str
    confidence: float
    timestamp: str
    location: str
    created_at: str


class DetectionHistoryResponse(BaseModel):
    """Schema for person detection history response"""
    status: str
    person: str
    detections_count: int
    detections: list[DetectionHistoryItem]

    class Config:
        populate_by_name = True

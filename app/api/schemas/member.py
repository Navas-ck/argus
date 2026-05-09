from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class MemberCreateRequest(BaseModel):
    """Schema for creating a member"""
    name: str = Field(..., min_length=1, max_length=100, description="Member's full name")


class MemberResponse(BaseModel):
    """Schema for member response"""
    name: str
    photo_count: int
    photos: list[str]


class MembersListResponse(BaseModel):
    """Schema for members list response"""
    status: str
    total_members: int
    members: list[MemberResponse]


class MemberCreateResponse(BaseModel):
    """Schema for create member response"""
    status: str
    message: str
    member_path: str
    photo_path: str

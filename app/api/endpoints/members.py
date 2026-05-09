from fastapi import APIRouter, File, UploadFile, Form
from fastapi.responses import JSONResponse
from app.utils.storage import FileStorage
from app.api.schemas.member import MemberCreateResponse, MembersListResponse, MemberResponse
from app.config import settings
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/members", tags=["Members"])


@router.post("/create", status_code=201, response_model=MemberCreateResponse, name="Create Member")
async def create_member(name: str = Form(...), photo: UploadFile = File(...)):
    """
    Create a new member with photo upload
    
    Stores member data in dataset/{name}/ directory
    
    Args:
        name: Member's full name
        photo: Photo file (jpg, jpeg, png)
    
    Returns:
        Success/failure response with member details
    """
    try:
        # Validate file extension
        if not FileStorage.validate_file_extension(photo.filename):
            return JSONResponse(
                status_code=400,
                content={"error": f"Invalid file type. Allowed: {settings.ALLOWED_EXTENSIONS}"}
            )
        
        # Read file content
        content = await photo.read()
        
        # Save photo
        success, result = FileStorage.save_photo(name, photo.filename, content)
        
        if not success:
            return JSONResponse(
                status_code=500,
                content={"error": f"Failed to save photo: {result}"}
            )
        
        return MemberCreateResponse(
            status="success",
            message=f"Member '{name}' created successfully",
            member_path=str(FileStorage.create_member_directory(name)),
            photo_path=result
        )
    
    except Exception as e:
        logger.error(f"Error creating member: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": f"Failed to create member: {str(e)}"}
        )


@router.get("", response_model=MembersListResponse, name="Get All Members")
async def get_members():
    """
    Get all registered members from dataset directory
    
    Returns:
        List of members with their photos count and details
    """
    try:
        members = FileStorage.get_all_members()
        
        return MembersListResponse(
            status="success",
            total_members=len(members),
            members=[MemberResponse(**m) for m in members]
        )
    
    except Exception as e:
        logger.error(f"Error getting members: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": f"Failed to retrieve members: {str(e)}"}
        )


@router.delete("/{name}", name="Delete Member")
async def delete_member(name: str):
    """
    Delete a member and all their photos from the dataset
    
    Args:
        name: Name of the member to delete
        
    Returns:
        Success or failure message
    """
    try:
        success, message = FileStorage.delete_member(name)
        
        if not success:
            if "does not exist" in message:
                return JSONResponse(
                    status_code=404,
                    content={"error": message}
                )
            return JSONResponse(
                status_code=500,
                content={"error": message}
            )
            
        return {"status": "success", "message": message}
        
    except Exception as e:
        logger.error(f"Error deleting member {name}: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": f"Failed to delete member: {str(e)}"}
        )


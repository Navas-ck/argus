import os
from pathlib import Path
from typing import Optional, Tuple
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class FileStorage:
    """Handles file storage operations"""
    
    @staticmethod
    def ensure_dataset_directory() -> Path:
        """Ensure dataset directory exists"""
        dataset_dir = Path(settings.DATASET_DIR)
        dataset_dir.mkdir(exist_ok=True)
        return dataset_dir
    
    @staticmethod
    def validate_file_extension(filename: str) -> bool:
        """Validate if file has allowed extension"""
        file_ext = os.path.splitext(filename)[1].lower()
        return file_ext in settings.ALLOWED_EXTENSIONS
    
    @staticmethod
    def create_member_directory(member_name: str) -> Path:
        """Create and return member directory"""
        dataset_dir = FileStorage.ensure_dataset_directory()
        member_dir = dataset_dir / member_name
        member_dir.mkdir(exist_ok=True)
        return member_dir
    
    @staticmethod
    def save_photo(member_name: str, filename: str, file_content: bytes) -> Tuple[bool, str]:
        """
        Save photo file to member directory
        
        Args:
            member_name: Name of the member
            filename: Name of the photo file
            file_content: Binary content of the file
        
        Returns:
            Tuple of (success: bool, file_path: str)
        """
        try:
            member_dir = FileStorage.create_member_directory(member_name)
            file_path = member_dir / filename
            
            with open(file_path, "wb") as f:
                f.write(file_content)
            
            logger.info(f"Photo saved: {file_path}")
            return True, str(file_path)
        except Exception as e:
            logger.error(f"Failed to save photo: {e}")
            return False, str(e)
    
    @staticmethod
    def get_all_members() -> list:
        """
        Get all members and their photos from dataset directory
        
        Returns:
            List of members with their photo information
        """
        members = []
        dataset_dir = FileStorage.ensure_dataset_directory()
        
        try:
            if dataset_dir.exists():
                for member_dir in dataset_dir.iterdir():
                    if member_dir.is_dir():
                        photos = [p.name for p in member_dir.glob("*.*")]
                        members.append({
                            "name": member_dir.name,
                            "photo_count": len(photos),
                            "photos": photos
                        })
            
            logger.info(f"Retrieved {len(members)} members from dataset")
            return members
        except Exception as e:
            logger.error(f"Failed to get members: {e}")
            return []

    
    @staticmethod
    def delete_member(member_name: str) -> Tuple[bool, str]:
        """
        Delete a member and all their photos from the dataset
        
        Args:
            member_name: Name of the member to delete
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            dataset_dir = FileStorage.ensure_dataset_directory()
            member_dir = dataset_dir / member_name
            
            if not member_dir.exists() or not member_dir.is_dir():
                return False, f"Member '{member_name}' does not exist"
            
            # Delete all files in the directory
            for item in member_dir.iterdir():
                if item.is_file():
                    item.unlink()
            
            # Delete the empty directory
            member_dir.rmdir()
            
            logger.info(f"Successfully deleted member: {member_name}")
            return True, f"Member '{member_name}' deleted successfully"
            
        except Exception as e:
            logger.error(f"Failed to delete member {member_name}: {e}")
            return False, str(e)

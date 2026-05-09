"""
Video streaming module for real-time detection feed
"""
import cv2
import threading
from queue import Queue
from typing import Optional

# Global frame buffer
frame_buffer = {
    "frame": None,
    "lock": threading.Lock(),
    "metadata": {
        "fps": 0,
        "timestamp": None,
        "persons_detected": []
    }
}


def update_frame(frame, fps=0, persons_detected=None):
    """
    Update the current frame for streaming
    
    Args:
        frame: OpenCV frame (numpy array)
        fps: Frames per second
        persons_detected: List of detected persons
    """
    with frame_buffer["lock"]:
        # Encode frame to JPEG
        ret, jpeg = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
        if ret:
            frame_buffer["frame"] = jpeg.tobytes()
            frame_buffer["metadata"]["fps"] = fps
            frame_buffer["metadata"]["persons_detected"] = persons_detected or []


def get_frame():
    """
    Get the current frame for streaming
    
    Returns:
        JPEG encoded frame bytes or None
    """
    with frame_buffer["lock"]:
        return frame_buffer["frame"]


def get_metadata():
    """
    Get frame metadata
    
    Returns:
        Metadata dictionary
    """
    with frame_buffer["lock"]:
        return frame_buffer["metadata"].copy()

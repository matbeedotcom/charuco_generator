"""Calibration configuration module."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class CalibrationConfig:
    """Configuration for camera calibration process."""
    
    # Calibration flags
    fix_aspect_ratio: bool = True
    zero_tangent_dist: bool = False
    fix_principal_point: bool = False
    rational_model: bool = False
    
    # Detection parameters
    min_corners_detection: int = 4
    min_images_calibration: int = 3
    
    # Visualization
    show_detection: bool = False
    detection_delay_ms: int = 1000
    
    # Live capture settings
    target_images: int = 20
    auto_capture: bool = False
    capture_delay: float = 2.0
    camera_index: int = 0
    camera_width: Optional[int] = 1920
    camera_height: Optional[int] = 1080
    
    # Output settings
    save_undistorted_samples: bool = False
    output_format: str = "json"  # json, yaml, xml
    
    def get_calibration_flags(self) -> int:
        """Get OpenCV calibration flags based on configuration."""
        import cv2
        
        flags = 0
        
        if self.fix_aspect_ratio:
            flags |= cv2.CALIB_FIX_ASPECT_RATIO
        
        if self.zero_tangent_dist:
            flags |= cv2.CALIB_ZERO_TANGENT_DIST
        
        if self.fix_principal_point:
            flags |= cv2.CALIB_FIX_PRINCIPAL_POINT
        
        if self.rational_model:
            flags |= cv2.CALIB_RATIONAL_MODEL
        
        return flags
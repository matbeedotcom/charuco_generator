"""Live camera capture and calibration module."""

import cv2
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

from ..config.board_config import CharucoBoardConfig
from ..config.calibration_config import CalibrationConfig
from ..utils.logger import get_logger
from .calibrator import CameraCalibrator


logger = get_logger(__name__)


class LiveCaptureCalibration:
    """Live camera capture for calibration."""
    
    def __init__(
        self, 
        board_config: CharucoBoardConfig,
        calibration_config: Optional[CalibrationConfig] = None,
        camera_index: int = 0,
        output_dir: Path = Path("data/images")
    ):
        """
        Initialize live capture.
        
        Args:
            board_config: Board configuration
            calibration_config: Calibration settings
            camera_index: Camera device index
            output_dir: Directory to save captured images
        """
        self.board_config = board_config
        self.calibration_config = calibration_config or CalibrationConfig()
        self.camera_index = camera_index
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize calibrator
        self.calibrator = CameraCalibrator(board_config, calibration_config)
        
        self.captured_images = []
        self.cap = None
    
    def start_capture(
        self, 
        target_images: int = 20,
        auto_capture: bool = False,
        capture_delay: float = 2.0
    ) -> bool:
        """
        Start live capture session.
        
        Args:
            target_images: Number of images to capture
            auto_capture: Enable automatic capture
            capture_delay: Delay between auto captures
        
        Returns:
            True if successful
        """
        # Open camera
        self.cap = cv2.VideoCapture(self.camera_index)
        if not self.cap.isOpened():
            logger.error(f"Failed to open camera {self.camera_index}")
            return False
        
        # Set camera properties
        camera_config = self.calibration_config
        if camera_config.camera_width:
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, camera_config.camera_width)
        if camera_config.camera_height:
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, camera_config.camera_height)
        
        # Get actual resolution
        width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        logger.info(f"Camera opened: {width}x{height}")
        logger.info(f"Target images: {target_images}")
        logger.info(f"Auto-capture: {'ON' if auto_capture else 'OFF'}")
        logger.info("Controls: SPACE=capture, C=toggle auto-capture, R=reset, S=calibrate, Q=quit")
        
        last_capture_time = 0
        auto_capture_enabled = auto_capture
        
        try:
            while True:
                ret, frame = self.cap.read()
                if not ret:
                    logger.error("Failed to read frame")
                    break
                
                # Detect corners
                corners, ids = self.calibrator.detect_charuco_corners(frame, visualize=False)
                board_detected = corners is not None
                
                # Auto capture
                current_time = time.time()
                if (auto_capture_enabled and 
                    board_detected and
                    current_time - last_capture_time > capture_delay and
                    len(self.captured_images) < target_images):
                    
                    self._capture_image(frame)
                    last_capture_time = current_time
                    logger.info(f"Auto-captured image {len(self.captured_images)}/{target_images}")
                
                # Create display frame
                display_frame = self._create_display_frame(
                    frame, corners, ids, board_detected,
                    len(self.captured_images), target_images, auto_capture_enabled
                )
                
                # Show frame
                cv2.imshow("Camera Calibration - Live Capture", display_frame)
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                
                if key == ord('q') or key == 27:  # Q or ESC
                    break
                elif key == ord(' '):  # SPACE - Manual capture
                    if board_detected:
                        self._capture_image(frame)
                        logger.info(f"Captured image {len(self.captured_images)}/{target_images}")
                    else:
                        logger.warning("No board detected - cannot capture")
                elif key == ord('c'):  # Toggle auto-capture
                    auto_capture_enabled = not auto_capture_enabled
                    logger.info(f"Auto-capture: {'ON' if auto_capture_enabled else 'OFF'}")
                elif key == ord('r'):  # Reset
                    self.captured_images = []
                    logger.info("Reset captured images")
                elif key == ord('s'):  # Start calibration
                    if len(self.captured_images) >= self.calibration_config.min_images_calibration:
                        self._perform_calibration()
                    else:
                        min_images = self.calibration_config.min_images_calibration
                        logger.warning(f"Need at least {min_images} images (have {len(self.captured_images)})")
            
        finally:
            # Cleanup
            if self.cap:
                self.cap.release()
            cv2.destroyAllWindows()
        
        return True
    
    def _capture_image(self, frame):
        """Capture and save an image."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
        filename = self.output_dir / f"capture_{timestamp}.jpg"
        
        cv2.imwrite(str(filename), frame)
        self.captured_images.append(str(filename))
    
    def _create_display_frame(
        self, frame, corners, ids, board_detected, 
        captured, target, auto_capture
    ):
        """Create display frame with overlay."""
        from ..utils.visualization import draw_detection_overlay
        
        info_text = f"Captured: {captured}/{target}"
        if auto_capture:
            info_text += " | AUTO"
        
        return draw_detection_overlay(
            frame, corners, ids, board_detected, info_text
        )
    
    def _perform_calibration(self):
        """Perform calibration with captured images."""
        logger.info("Starting calibration with captured images...")
        
        # Convert string paths to Path objects
        image_paths = [Path(p) for p in self.captured_images]
        
        result = self.calibrator.calibrate_from_images(image_paths)
        
        if result:
            # Save calibration
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"calibration_{timestamp}.json"
            result.save(Path(output_file))
            
            logger.info("Calibration completed successfully!")
            result.print_summary()
            
            # Show undistorted preview if camera is still active
            self._show_undistorted_preview(result)
        else:
            logger.error("Calibration failed!")
    
    def _show_undistorted_preview(self, result):
        """Show undistorted camera preview."""
        if not self.cap or not self.cap.isOpened():
            return
        
        logger.info("Showing undistorted preview (Press Q to exit)...")
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            # Undistort frame
            undistorted = self.calibrator.undistort_image(frame, result)
            
            # Create side-by-side comparison
            from ..utils.visualization import create_calibration_visualization
            comparison = create_calibration_visualization(frame, undistorted)
            
            # Scale for display
            scale = 1400 / max(comparison.shape[:2])
            if scale < 1:
                new_size = (int(comparison.shape[1] * scale),
                          int(comparison.shape[0] * scale))
                comparison = cv2.resize(comparison, new_size)
            
            cv2.imshow("Calibration Result", comparison)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cv2.destroyAllWindows()
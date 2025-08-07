"""Camera calibration module."""

import cv2
import numpy as np
from pathlib import Path
from typing import List, Optional, Tuple
from datetime import datetime

from ..config.board_config import CharucoBoardConfig
from ..config.calibration_config import CalibrationConfig
from ..utils.logger import get_logger, CalibrationLogger
from ..utils.file_utils import find_images
from .board_generator import CharucoBoardGenerator
from .models import CalibrationResult


logger = get_logger(__name__)


class CameraCalibrator:
    """Camera calibration using CharuCo boards."""
    
    def __init__(
        self, 
        board_config: CharucoBoardConfig,
        calibration_config: Optional[CalibrationConfig] = None
    ):
        """
        Initialize calibrator.
        
        Args:
            board_config: Board configuration
            calibration_config: Calibration settings
        """
        self.board_config = board_config
        self.calibration_config = calibration_config or CalibrationConfig()
        
        # Create board generator for standard boards
        self.generator = CharucoBoardGenerator(board_config, auto_select_dict=False)
        
        if self.generator.board is not None:
            self.board = self.generator.board
            self.aruco_dict = self.generator.aruco_dict
            self.detector = cv2.aruco.ArucoDetector(self.aruco_dict)
        else:
            # For oversized boards, we can't use standard calibration
            logger.warning("Oversized boards not supported for calibration")
            self.board = None
            self.aruco_dict = None
            self.detector = None
        
        self.cal_logger = CalibrationLogger()
    
    def detect_charuco_corners(
        self, 
        image: np.ndarray, 
        visualize: bool = False
    ) -> Tuple[Optional[np.ndarray], Optional[np.ndarray]]:
        """
        Detect CharuCo corners in an image.
        
        Args:
            image: Input image
            visualize: Whether to show detection results
        
        Returns:
            Tuple of (charuco_corners, charuco_ids) or (None, None) if detection fails
        """
        if self.detector is None or self.board is None:
            return None, None
        
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        
        # Detect ArUco markers
        corners, ids, rejected = self.detector.detectMarkers(gray)
        
        if ids is not None and len(ids) > 0:
            # Interpolate CharuCo corners
            try:
                # Try the older API first
                retval, charuco_corners, charuco_ids = cv2.aruco.interpolateCornersCharuco(
                    corners, ids, gray, self.board
                )
            except AttributeError:
                # Try newer API (OpenCV 4.7+)
                try:
                    # Ensure corners are in the right format
                    formatted_corners = [c.reshape(-1, 1, 2) for c in corners]
                    charuco_corners, charuco_ids = self.board.matchImagePoints(formatted_corners, ids)
                    retval = charuco_corners is not None and len(charuco_corners) > 0
                except:
                    # If all else fails, return None
                    return None, None
            
            min_corners = self.calibration_config.min_corners_detection
            if retval and charuco_corners is not None and len(charuco_corners) >= min_corners:
                if visualize:
                    vis_image = image.copy()
                    try:
                        cv2.aruco.drawDetectedCornersCharuco(vis_image, charuco_corners, charuco_ids)
                        cv2.aruco.drawDetectedMarkers(vis_image, corners, ids)
                    except:
                        # Fallback for different OpenCV versions
                        if len(charuco_corners) > 0:
                            cv2.drawChessboardCorners(
                                vis_image, (1, len(charuco_corners)), charuco_corners, True
                            )
                        if len(corners) > 0:
                            cv2.aruco.drawDetectedMarkers(vis_image, corners, ids)
                    
                    # Resize for display
                    scale = 800 / max(vis_image.shape[:2])
                    if scale < 1:
                        new_size = (int(vis_image.shape[1] * scale), 
                                  int(vis_image.shape[0] * scale))
                        vis_image = cv2.resize(vis_image, new_size)
                    
                    cv2.imshow("CharuCo Detection", vis_image)
                    cv2.waitKey(self.calibration_config.detection_delay_ms)
                
                return charuco_corners, charuco_ids
        
        return None, None
    
    def calibrate_from_images(
        self, 
        image_paths: List[Path], 
        visualize: bool = False
    ) -> Optional[CalibrationResult]:
        """
        Calibrate camera from a set of images.
        
        Args:
            image_paths: List of image file paths
            visualize: Whether to show detection results
        
        Returns:
            CalibrationResult or None if calibration fails
        """
        if self.board is None:
            logger.error("Cannot calibrate with oversized board")
            return None
        
        self.cal_logger.start_session(f"Calibration from {len(image_paths)} images")
        
        all_charuco_corners = []
        all_charuco_ids = []
        image_size = None
        successful_images = []
        failed_images = []
        
        logger.info(f"Processing {len(image_paths)} images...")
        
        for idx, image_path in enumerate(image_paths):
            logger.debug(f"[{idx+1}/{len(image_paths)}] Processing: {image_path.name}")
            
            image = cv2.imread(str(image_path))
            if image is None:
                logger.warning(f"Failed to load image: {image_path}")
                failed_images.append(str(image_path))
                self.cal_logger.log_detection(str(image_path), False)
                continue
            
            if image_size is None:
                image_size = (image.shape[1], image.shape[0])
            
            charuco_corners, charuco_ids = self.detect_charuco_corners(image, visualize)
            
            if charuco_corners is not None:
                all_charuco_corners.append(charuco_corners)
                all_charuco_ids.append(charuco_ids)
                successful_images.append(str(image_path))
                self.cal_logger.log_detection(str(image_path), True, len(charuco_corners))
                logger.debug(f"✓ Detected {len(charuco_corners)} corners")
            else:
                failed_images.append(str(image_path))
                self.cal_logger.log_detection(str(image_path), False)
                logger.debug("✗ No corners detected")
        
        if visualize:
            cv2.destroyAllWindows()
        
        min_images = self.calibration_config.min_images_calibration
        if len(all_charuco_corners) < min_images:
            logger.error(f"Need at least {min_images} images with detected corners for calibration")
            self.cal_logger.log_calibration_result(0.0, False)
            self.cal_logger.end_session()
            return None
        
        logger.info(f"Successfully processed {len(successful_images)} images")
        logger.info("Starting calibration...")
        
        # Perform camera calibration
        calibration_flags = self.calibration_config.get_calibration_flags()
        
        try:
            # Try the newer API first (OpenCV 4.7+)
            obj_points = []
            img_points = []
            
            for corners, ids in zip(all_charuco_corners, all_charuco_ids):
                obj_pts = self.board.getChessboardCorners()[ids.flatten()]
                obj_points.append(obj_pts)
                img_points.append(corners.reshape(-1, 2))
            
            retval, camera_matrix, dist_coeffs, rvecs, tvecs = cv2.calibrateCamera(
                obj_points,
                img_points,
                image_size,
                None,
                None,
                flags=calibration_flags
            )
        except:
            # Fall back to older API
            try:
                retval, camera_matrix, dist_coeffs, rvecs, tvecs = cv2.aruco.calibrateCameraCharuco(
                    all_charuco_corners,
                    all_charuco_ids,
                    self.board,
                    image_size,
                    None,
                    None,
                    flags=calibration_flags
                )
            except Exception as e:
                logger.error(f"Calibration failed: {e}")
                self.cal_logger.log_calibration_result(0.0, False)
                self.cal_logger.end_session()
                return None
        
        if not retval:
            logger.error("Calibration failed")
            self.cal_logger.log_calibration_result(0.0, False)
            self.cal_logger.end_session()
            return None
        
        # Calculate reprojection error
        total_error = 0
        total_points = 0
        
        for i in range(len(all_charuco_corners)):
            obj_points = self.board.getChessboardCorners()[all_charuco_ids[i].flatten()]
            img_points_reprojected, _ = cv2.projectPoints(
                obj_points, rvecs[i], tvecs[i], camera_matrix, dist_coeffs
            )
            img_points_reprojected = img_points_reprojected.reshape(-1, 2)
            error = cv2.norm(all_charuco_corners[i].reshape(-1, 2), 
                           img_points_reprojected, cv2.NORM_L2)
            total_error += error
            total_points += len(all_charuco_corners[i])
        
        mean_error = total_error / total_points if total_points > 0 else 0
        
        # Create result object
        result = CalibrationResult(
            camera_matrix=camera_matrix,
            distortion_coefficients=dist_coeffs,
            rvecs=rvecs,
            tvecs=tvecs,
            reprojection_error=mean_error,
            image_size=image_size,
            successful_images=successful_images,
            failed_images=failed_images,
            board_config=self.board_config.to_dict(),
            calibration_timestamp=datetime.now().isoformat(),
            opencv_version=cv2.__version__
        )
        
        self.cal_logger.log_calibration_result(mean_error, True)
        self.cal_logger.end_session()
        
        logger.info("✓ Calibration completed successfully!")
        return result
    
    def calibrate_from_directory(
        self, 
        directory: Path, 
        visualize: bool = False
    ) -> Optional[CalibrationResult]:
        """
        Calibrate camera from all images in a directory.
        
        Args:
            directory: Directory containing calibration images
            visualize: Whether to show detection results
        
        Returns:
            CalibrationResult or None if calibration fails
        """
        # Find all images
        try:
            image_paths = find_images(directory)
        except FileNotFoundError as e:
            logger.error(str(e))
            return None
        
        if not image_paths:
            logger.error(f"No images found in {directory}")
            return None
        
        logger.info(f"Found {len(image_paths)} images in {directory}")
        return self.calibrate_from_images(image_paths, visualize)
    
    def undistort_image(
        self, 
        image: np.ndarray, 
        calibration: CalibrationResult,
        crop: bool = True
    ) -> np.ndarray:
        """
        Undistort an image using calibration results.
        
        Args:
            image: Input distorted image
            calibration: Calibration results
            crop: Whether to crop the result to remove black borders
        
        Returns:
            Undistorted image
        """
        h, w = image.shape[:2]
        
        # Get optimal new camera matrix
        new_camera_matrix, roi = cv2.getOptimalNewCameraMatrix(
            calibration.camera_matrix,
            calibration.distortion_coefficients,
            (w, h), 1, (w, h)
        )
        
        # Undistort
        undistorted = cv2.undistort(
            image,
            calibration.camera_matrix,
            calibration.distortion_coefficients,
            None,
            new_camera_matrix
        )
        
        # Crop if requested
        if crop and roi != (0, 0, 0, 0):
            x, y, w, h = roi
            undistorted = undistorted[y:y+h, x:x+w]
        
        return undistorted
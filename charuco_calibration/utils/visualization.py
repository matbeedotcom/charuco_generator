"""Visualization utilities."""

import cv2
import numpy as np
from typing import Tuple, Optional


def create_board_preview(
    board_image: np.ndarray,
    max_size: int = 800,
    add_grid: bool = True
) -> np.ndarray:
    """
    Create a preview of the board image.
    
    Args:
        board_image: Board image
        max_size: Maximum dimension for preview
        add_grid: Whether to add grid overlay
    
    Returns:
        Preview image
    """
    # Scale image if needed
    h, w = board_image.shape[:2]
    scale = min(max_size / h, max_size / w, 1.0)
    
    if scale < 1.0:
        new_size = (int(w * scale), int(h * scale))
        preview = cv2.resize(board_image, new_size)
    else:
        preview = board_image.copy()
    
    # Convert to color if grayscale
    if len(preview.shape) == 2:
        preview = cv2.cvtColor(preview, cv2.COLOR_GRAY2BGR)
    
    # Add grid if requested
    if add_grid:
        h, w = preview.shape[:2]
        # Draw horizontal lines
        for y in range(0, h, h // 10):
            cv2.line(preview, (0, y), (w, y), (0, 255, 0), 1)
        # Draw vertical lines
        for x in range(0, w, w // 10):
            cv2.line(preview, (x, 0), (x, h), (0, 255, 0), 1)
    
    return preview


def draw_detection_overlay(
    image: np.ndarray,
    corners: Optional[np.ndarray] = None,
    ids: Optional[np.ndarray] = None,
    board_detected: bool = False,
    info_text: Optional[str] = None
) -> np.ndarray:
    """
    Draw detection overlay on image.
    
    Args:
        image: Input image
        corners: Detected corners
        ids: Detected marker IDs
        board_detected: Whether board was detected
        info_text: Additional text to display
    
    Returns:
        Image with overlay
    """
    overlay = image.copy()
    h, w = overlay.shape[:2]
    
    # Draw detected corners
    if corners is not None and len(corners) > 0:
        try:
            cv2.aruco.drawDetectedCornersCharuco(overlay, corners, ids)
        except:
            # Fallback for different OpenCV versions
            if len(corners) > 0:
                cv2.drawChessboardCorners(overlay, (1, len(corners)), corners, True)
    
    # Add status bar
    status_h = 60
    cv2.rectangle(overlay, (0, 0), (w, status_h), (0, 0, 0), -1)
    
    # Semi-transparent overlay
    result = cv2.addWeighted(overlay, 0.3, image, 0.7, 0)
    
    # Add status text
    status_color = (0, 255, 0) if board_detected else (0, 0, 255)
    status_text = "Board Detected" if board_detected else "No Board"
    
    cv2.putText(result, status_text, (10, 25),
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)
    
    if info_text:
        cv2.putText(result, info_text, (10, 50),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    # Add corner count if detected
    if corners is not None:
        corner_text = f"Corners: {len(corners)}"
        cv2.putText(result, corner_text, (w - 150, 25),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
    
    return result


def create_calibration_visualization(
    original: np.ndarray,
    undistorted: np.ndarray,
    title: str = "Calibration Result"
) -> np.ndarray:
    """
    Create side-by-side comparison of original and undistorted images.
    
    Args:
        original: Original distorted image
        undistorted: Undistorted image
        title: Title for visualization
    
    Returns:
        Comparison image
    """
    # Ensure same size
    h1, w1 = original.shape[:2]
    h2, w2 = undistorted.shape[:2]
    
    if (h1, w1) != (h2, w2):
        undistorted = cv2.resize(undistorted, (w1, h1))
    
    # Create side-by-side view
    comparison = np.hstack([original, undistorted])
    
    # Add labels
    label_h = 40
    labeled = np.zeros((h1 + label_h, w1 * 2, 3), dtype=np.uint8)
    labeled[label_h:, :] = comparison if len(comparison.shape) == 3 else cv2.cvtColor(comparison, cv2.COLOR_GRAY2BGR)
    
    # Add text labels
    cv2.putText(labeled, "Original", (10, 30),
               cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    cv2.putText(labeled, "Undistorted", (w1 + 10, 30),
               cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    
    return labeled


def draw_3d_axis(
    image: np.ndarray,
    camera_matrix: np.ndarray,
    dist_coeffs: np.ndarray,
    rvec: np.ndarray,
    tvec: np.ndarray,
    length: float = 0.1
) -> np.ndarray:
    """
    Draw 3D coordinate axis on image.
    
    Args:
        image: Input image
        camera_matrix: Camera matrix
        dist_coeffs: Distortion coefficients
        rvec: Rotation vector
        tvec: Translation vector
        length: Axis length in meters
    
    Returns:
        Image with 3D axis
    """
    # Define axis points
    axes = np.array([
        [0, 0, 0],
        [length, 0, 0],  # X axis - red
        [0, length, 0],  # Y axis - green
        [0, 0, length]   # Z axis - blue
    ], dtype=np.float32)
    
    # Project points
    projected, _ = cv2.projectPoints(axes, rvec, tvec, camera_matrix, dist_coeffs)
    projected = projected.reshape(-1, 2).astype(int)
    
    result = image.copy()
    
    # Draw axes
    origin = tuple(projected[0])
    cv2.arrowedLine(result, origin, tuple(projected[1]), (0, 0, 255), 5)  # X - red
    cv2.arrowedLine(result, origin, tuple(projected[2]), (0, 255, 0), 5)  # Y - green
    cv2.arrowedLine(result, origin, tuple(projected[3]), (255, 0, 0), 5)  # Z - blue
    
    return result
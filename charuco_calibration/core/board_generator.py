"""CharuCo board generation module."""

import cv2
import numpy as np
from pathlib import Path
from typing import Tuple, Optional, Dict, Any
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

from ..config.board_config import CharucoBoardConfig
from ..utils.logger import get_logger


logger = get_logger(__name__)


class CharucoBoardGenerator:
    """Generate CharuCo boards for camera calibration."""
    
    # Available ArUco dictionaries
    ARUCO_DICTS = {
        "DICT_4X4_50": cv2.aruco.DICT_4X4_50,
        "DICT_4X4_100": cv2.aruco.DICT_4X4_100,
        "DICT_4X4_250": cv2.aruco.DICT_4X4_250,
        "DICT_4X4_1000": cv2.aruco.DICT_4X4_1000,
        "DICT_5X5_50": cv2.aruco.DICT_5X5_50,
        "DICT_5X5_100": cv2.aruco.DICT_5X5_100,
        "DICT_5X5_250": cv2.aruco.DICT_5X5_250,
        "DICT_5X5_1000": cv2.aruco.DICT_5X5_1000,
        "DICT_6X6_50": cv2.aruco.DICT_6X6_50,
        "DICT_6X6_100": cv2.aruco.DICT_6X6_100,
        "DICT_6X6_250": cv2.aruco.DICT_6X6_250,
        "DICT_6X6_1000": cv2.aruco.DICT_6X6_1000,
        "DICT_7X7_50": cv2.aruco.DICT_7X7_50,
        "DICT_7X7_100": cv2.aruco.DICT_7X7_100,
        "DICT_7X7_250": cv2.aruco.DICT_7X7_250,
        "DICT_7X7_1000": cv2.aruco.DICT_7X7_1000,
        "DICT_ARUCO_ORIGINAL": cv2.aruco.DICT_ARUCO_ORIGINAL
    }
    
    # Dictionary metadata
    DICT_METADATA = [
        ("DICT_4X4_50", 50, 4),
        ("DICT_4X4_100", 100, 4),
        ("DICT_4X4_250", 250, 4),
        ("DICT_4X4_1000", 1000, 4),
        ("DICT_5X5_50", 50, 5),
        ("DICT_5X5_100", 100, 5),
        ("DICT_5X5_250", 250, 5),
        ("DICT_5X5_1000", 1000, 5),
        ("DICT_6X6_50", 50, 6),
        ("DICT_6X6_100", 100, 6),
        ("DICT_6X6_250", 250, 6),
        ("DICT_6X6_1000", 1000, 6),
        ("DICT_7X7_50", 50, 7),
        ("DICT_7X7_100", 100, 7),
        ("DICT_7X7_250", 250, 7),
        ("DICT_7X7_1000", 1000, 7),
        ("DICT_ARUCO_ORIGINAL", 1024, 5),
    ]
    
    def __init__(self, config: CharucoBoardConfig, auto_select_dict: bool = True):
        """
        Initialize board generator.
        
        Args:
            config: Board configuration
            auto_select_dict: Whether to automatically select appropriate dictionary
        """
        self.config = config
        self.is_oversized = False
        self.allow_id_reuse = False
        self.max_marker_id = 0
        
        if auto_select_dict:
            self._auto_select_dictionary()
        
        self._setup_board()
        logger.info(f"Initialized board generator: {self.config.squares_x}x{self.config.squares_y}")
    
    def _auto_select_dictionary(self) -> None:
        """Automatically select appropriate dictionary based on board size."""
        total_markers = self.config.get_total_markers()
        
        # Check if current dictionary is sufficient
        current_dict_markers = self._get_dict_marker_count(self.config.dictionary)
        
        if current_dict_markers and current_dict_markers >= total_markers:
            logger.debug(f"Current dictionary {self.config.dictionary} is sufficient")
            return
        
        # Find the smallest dictionary that can accommodate the markers
        selected_dict = None
        for name, count, bits in self.DICT_METADATA:
            if count >= total_markers:
                selected_dict = name
                break
        
        if selected_dict is None:
            # Use the largest available dictionary and allow ID reuse
            selected_dict = "DICT_ARUCO_ORIGINAL"
            max_markers = 1024
            
            logger.warning(
                f"Board size {self.config.squares_x}x{self.config.squares_y} requires {total_markers} markers. "
                f"Using {selected_dict} with {max_markers} unique IDs. "
                f"Marker IDs will be reused cyclically."
            )
            
            self.config.dictionary = selected_dict
            self.allow_id_reuse = True
            self.max_marker_id = max_markers
        else:
            # Update configuration with auto-selected dictionary
            if self.config.dictionary != selected_dict:
                logger.info(f"Auto-selected dictionary: {selected_dict} (needs {total_markers} markers)")
                self.config.dictionary = selected_dict
            self.allow_id_reuse = False
    
    def _get_dict_marker_count(self, dict_name: str) -> Optional[int]:
        """Get number of markers in a dictionary."""
        for name, count, bits in self.DICT_METADATA:
            if name == dict_name:
                return count
        return None
    
    def _setup_board(self) -> None:
        """Initialize ArUco dictionary and CharuCo board."""
        if self.config.dictionary not in self.ARUCO_DICTS:
            raise ValueError(f"Unknown dictionary: {self.config.dictionary}")
        
        # Get ArUco dictionary
        aruco_dict_id = self.ARUCO_DICTS[self.config.dictionary]
        self.aruco_dict = cv2.aruco.getPredefinedDictionary(aruco_dict_id)
        
        # For oversized boards, store flag for custom generation
        self.is_oversized = self.allow_id_reuse
        
        if self.is_oversized:
            # Don't create standard board for oversized, we'll generate manually
            self.board = None
            total_markers = self.config.get_total_markers()
            logger.info(f"Board will contain {total_markers} markers using cyclic ID assignment")
        else:
            # Standard board creation
            self.board = cv2.aruco.CharucoBoard(
                (self.config.squares_x, self.config.squares_y),
                self.config.square_length,
                self.config.marker_length,
                self.aruco_dict
            )
            # Set legacy pattern for compatibility
            self.board.setLegacyPattern(True)
    
    def generate_board_image(self, size_pixels: Optional[Tuple[int, int]] = None) -> np.ndarray:
        """
        Generate CharuCo board image.
        
        Args:
            size_pixels: Output image size (width, height) in pixels.
                        If None, calculates based on physical size and DPI.
        
        Returns:
            Board image as numpy array
        """
        if size_pixels is None:
            size_pixels = self._calculate_image_size()
        
        # Generate board image
        if self.is_oversized:
            board_image = self._generate_oversized_board(size_pixels)
        else:
            board_image = self.board.generateImage(size_pixels)
        
        # Add margins
        board_image = self._add_margins(board_image)
        
        return board_image
    
    def _calculate_image_size(self) -> Tuple[int, int]:
        """Calculate image size based on physical dimensions and DPI."""
        board_width_m = (self.config.squares_x * self.config.square_length + 
                        2 * self.config.margins)
        board_height_m = (self.config.squares_y * self.config.square_length + 
                         2 * self.config.margins)
        
        # Convert to pixels (1 inch = 0.0254 meters)
        width_px = int(board_width_m / 0.0254 * self.config.dpi)
        height_px = int(board_height_m / 0.0254 * self.config.dpi)
        
        return (width_px, height_px)
    
    def _add_margins(self, board_image: np.ndarray) -> np.ndarray:
        """Add white margins to board image."""
        if self.config.margins > 0:
            margin_px = int(self.config.margins / 0.0254 * self.config.dpi)
            board_image = cv2.copyMakeBorder(
                board_image,
                margin_px, margin_px, margin_px, margin_px,
                cv2.BORDER_CONSTANT,
                value=255
            )
        return board_image
    
    def _generate_oversized_board(self, size_pixels: Tuple[int, int]) -> np.ndarray:
        """Generate oversized CharuCo board with cycling marker IDs."""
        width, height = size_pixels
        
        # Create white background
        board_image = np.ones((height, width), dtype=np.uint8) * 255
        
        # Calculate square and marker sizes in pixels
        square_width = width / self.config.squares_x
        square_height = height / self.config.squares_y
        marker_width = square_width * (self.config.marker_length / self.config.square_length)
        marker_height = square_height * (self.config.marker_length / self.config.square_length)
        
        # Draw chessboard pattern
        for row in range(self.config.squares_y):
            for col in range(self.config.squares_x):
                if (row + col) % 2 == 0:  # Black square
                    x1 = int(col * square_width)
                    y1 = int(row * square_height)
                    x2 = int((col + 1) * square_width)
                    y2 = int((row + 1) * square_height)
                    cv2.rectangle(board_image, (x1, y1), (x2, y2), 0, -1)
        
        # Add ArUco markers on white squares
        marker_id = 0
        for row in range(self.config.squares_y):
            for col in range(self.config.squares_x):
                if (row + col) % 2 == 1:  # White square - place marker
                    # Calculate marker position (centered in square)
                    center_x = (col + 0.5) * square_width
                    center_y = (row + 0.5) * square_height
                    
                    # Generate marker with cycling ID
                    current_id = marker_id % self.max_marker_id
                    marker_size = int(min(marker_width, marker_height))
                    
                    try:
                        marker_img = cv2.aruco.generateImageMarker(
                            self.aruco_dict, current_id, marker_size
                        )
                        
                        # Calculate position to place marker
                        x1 = int(center_x - marker_size / 2)
                        y1 = int(center_y - marker_size / 2)
                        x2 = x1 + marker_size
                        y2 = y1 + marker_size
                        
                        # Ensure we're within bounds
                        if x1 >= 0 and y1 >= 0 and x2 <= width and y2 <= height:
                            board_image[y1:y2, x1:x2] = marker_img
                    except Exception as e:
                        logger.error(f"Failed to generate marker {current_id}: {e}")
                    
                    marker_id += 1
        
        return board_image
    
    def save_board_image(self, filepath: Path, size_pixels: Optional[Tuple[int, int]] = None) -> None:
        """Save board image to file."""
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        board_image = self.generate_board_image(size_pixels)
        cv2.imwrite(str(filepath), board_image)
        logger.info(f"Board image saved to: {filepath}")
    
    def save_board_pdf(self, filepath: Path) -> None:
        """Save board as PDF for printing."""
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        # Generate board image
        board_image = self.generate_board_image()
        
        # Calculate figure size in inches
        height_px, width_px = board_image.shape[:2]
        width_in = width_px / self.config.dpi
        height_in = height_px / self.config.dpi
        
        # Create PDF
        with PdfPages(str(filepath)) as pdf:
            fig = plt.figure(figsize=(width_in, height_in), dpi=self.config.dpi)
            ax = fig.add_axes([0, 0, 1, 1])
            ax.axis('off')
            ax.imshow(board_image, cmap='gray', aspect='auto')
            
            pdf.savefig(fig, dpi=self.config.dpi)
            plt.close(fig)
        
        logger.info(f"Board PDF saved to: {filepath}")
    
    def get_board_info(self) -> Dict[str, Any]:
        """Get board information for calibration."""
        info = {
            'squares_x': self.config.squares_x,
            'squares_y': self.config.squares_y,
            'square_length': self.config.square_length,
            'marker_length': self.config.marker_length,
            'dictionary': self.config.dictionary,
            'total_corners': self.config.get_total_corners(),
            'total_markers': self.config.get_total_markers()
        }
        
        if self.is_oversized:
            info['oversized'] = True
            info['unique_ids'] = self.max_marker_id
            info['id_reuse_cycles'] = (
                info['total_markers'] // self.max_marker_id + 
                (1 if info['total_markers'] % self.max_marker_id else 0)
            )
        
        return info
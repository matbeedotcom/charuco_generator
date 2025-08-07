"""
CharuCo Camera Calibration Package

A comprehensive tool for camera calibration using CharuCo boards.
"""

__version__ = "1.0.0"
__author__ = "CharuCo Calibration Team"
__license__ = "MIT"

from .core.board_generator import CharucoBoardGenerator
from .core.calibrator import CameraCalibrator
from .core.capture import LiveCaptureCalibration
from .config.board_config import CharucoBoardConfig
from .utils.logger import get_logger

__all__ = [
    "CharucoBoardGenerator",
    "CameraCalibrator", 
    "LiveCaptureCalibration",
    "CharucoBoardConfig",
    "get_logger",
]
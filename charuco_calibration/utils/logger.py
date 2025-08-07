"""Logging utilities for CharuCo calibration."""

import logging
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime


def setup_logging(
    level: str = "INFO",
    log_file: Optional[Path] = None,
    format_string: Optional[str] = None
) -> None:
    """
    Setup logging configuration.
    
    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional log file path
        format_string: Optional custom format string
    """
    if format_string is None:
        format_string = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    handlers = [logging.StreamHandler(sys.stdout)]
    
    if log_file:
        log_file = Path(log_file)
        log_file.parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(log_file))
    
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format=format_string,
        handlers=handlers
    )


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance.
    
    Args:
        name: Logger name (usually __name__)
    
    Returns:
        Logger instance
    """
    return logging.getLogger(name)


class CalibrationLogger:
    """Specialized logger for calibration process."""
    
    def __init__(self, name: str = "CharuCoCalibration"):
        self.logger = get_logger(name)
        self.start_time = None
        self.metrics = {}
    
    def start_session(self, description: str = ""):
        """Start a calibration session."""
        self.start_time = datetime.now()
        self.logger.info(f"Starting calibration session: {description}")
        self.metrics = {
            "start_time": self.start_time.isoformat(),
            "description": description,
            "images_processed": 0,
            "successful_detections": 0,
            "failed_detections": 0
        }
    
    def log_detection(self, image_path: str, success: bool, corners_found: int = 0):
        """Log detection result."""
        self.metrics["images_processed"] += 1
        
        if success:
            self.metrics["successful_detections"] += 1
            self.logger.debug(f"✓ Detection successful: {image_path} ({corners_found} corners)")
        else:
            self.metrics["failed_detections"] += 1
            self.logger.warning(f"✗ Detection failed: {image_path}")
    
    def log_calibration_result(self, reprojection_error: float, success: bool):
        """Log calibration result."""
        if success:
            self.logger.info(f"✓ Calibration successful - Reprojection error: {reprojection_error:.4f}")
            self.metrics["calibration_success"] = True
            self.metrics["reprojection_error"] = reprojection_error
        else:
            self.logger.error("✗ Calibration failed")
            self.metrics["calibration_success"] = False
    
    def end_session(self):
        """End calibration session and log summary."""
        if self.start_time:
            duration = datetime.now() - self.start_time
            self.metrics["duration_seconds"] = duration.total_seconds()
            
            self.logger.info("="*50)
            self.logger.info("Calibration Session Summary")
            self.logger.info("="*50)
            self.logger.info(f"Duration: {duration}")
            self.logger.info(f"Images processed: {self.metrics['images_processed']}")
            self.logger.info(f"Successful detections: {self.metrics['successful_detections']}")
            self.logger.info(f"Failed detections: {self.metrics['failed_detections']}")
            
            if "calibration_success" in self.metrics:
                if self.metrics["calibration_success"]:
                    self.logger.info(f"Reprojection error: {self.metrics['reprojection_error']:.4f}")
            
            self.logger.info("="*50)
    
    def get_metrics(self) -> dict:
        """Get session metrics."""
        return self.metrics.copy()
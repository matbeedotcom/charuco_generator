"""File handling utilities."""

import json
import yaml
import glob
from pathlib import Path
from typing import List, Dict, Any, Optional
import cv2
import numpy as np


def ensure_directory(path: Path) -> Path:
    """
    Ensure directory exists, create if not.
    
    Args:
        path: Directory path
    
    Returns:
        Path object
    """
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def find_images(
    directory: Path,
    extensions: Optional[List[str]] = None,
    recursive: bool = False
) -> List[Path]:
    """
    Find all image files in a directory.
    
    Args:
        directory: Directory to search
        extensions: List of extensions to search for
        recursive: Whether to search recursively
    
    Returns:
        List of image paths
    """
    if extensions is None:
        extensions = ['jpg', 'jpeg', 'png', 'bmp', 'tiff', 'tif']
    
    directory = Path(directory)
    if not directory.exists():
        raise FileNotFoundError(f"Directory not found: {directory}")
    
    image_paths = []
    pattern = "**/*" if recursive else "*"
    
    for ext in extensions:
        image_paths.extend(directory.glob(f"{pattern}.{ext}"))
        image_paths.extend(directory.glob(f"{pattern}.{ext.upper()}"))
    
    return sorted(list(set(image_paths)))


def save_json(data: Dict[str, Any], filepath: Path, indent: int = 2) -> None:
    """Save data to JSON file."""
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    # Convert numpy arrays to lists
    def convert_numpy(obj):
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, dict):
            return {k: convert_numpy(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [convert_numpy(item) for item in obj]
        return obj
    
    converted_data = convert_numpy(data)
    
    with open(filepath, 'w') as f:
        json.dump(converted_data, f, indent=indent)


def load_json(filepath: Path) -> Dict[str, Any]:
    """Load data from JSON file."""
    filepath = Path(filepath)
    
    if not filepath.exists():
        raise FileNotFoundError(f"File not found: {filepath}")
    
    with open(filepath, 'r') as f:
        return json.load(f)


def save_yaml(data: Dict[str, Any], filepath: Path) -> None:
    """Save data to YAML file."""
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    # Convert numpy arrays to lists
    def convert_numpy(obj):
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, dict):
            return {k: convert_numpy(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [convert_numpy(item) for item in obj]
        return obj
    
    converted_data = convert_numpy(data)
    
    with open(filepath, 'w') as f:
        yaml.dump(converted_data, f, default_flow_style=False)


def load_yaml(filepath: Path) -> Dict[str, Any]:
    """Load data from YAML file."""
    filepath = Path(filepath)
    
    if not filepath.exists():
        raise FileNotFoundError(f"File not found: {filepath}")
    
    with open(filepath, 'r') as f:
        return yaml.safe_load(f)


def save_calibration_xml(
    camera_matrix: np.ndarray,
    dist_coeffs: np.ndarray,
    filepath: Path
) -> None:
    """Save calibration to OpenCV XML format."""
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    fs = cv2.FileStorage(str(filepath), cv2.FILE_STORAGE_WRITE)
    fs.write('camera_matrix', camera_matrix)
    fs.write('distortion_coefficients', dist_coeffs)
    fs.release()


def load_calibration_xml(filepath: Path) -> tuple:
    """Load calibration from OpenCV XML format."""
    filepath = Path(filepath)
    
    if not filepath.exists():
        raise FileNotFoundError(f"File not found: {filepath}")
    
    fs = cv2.FileStorage(str(filepath), cv2.FILE_STORAGE_READ)
    camera_matrix = fs.getNode('camera_matrix').mat()
    dist_coeffs = fs.getNode('distortion_coefficients').mat()
    fs.release()
    
    return camera_matrix, dist_coeffs
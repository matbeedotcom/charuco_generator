"""Data models for calibration results."""

import json
import numpy as np
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Tuple, Dict, Any, Optional


@dataclass
class CalibrationResult:
    """Store calibration results and metadata."""
    
    camera_matrix: np.ndarray
    distortion_coefficients: np.ndarray
    rvecs: List[np.ndarray] = field(default_factory=list)
    tvecs: List[np.ndarray] = field(default_factory=list)
    reprojection_error: float = 0.0
    image_size: Tuple[int, int] = (0, 0)
    successful_images: List[str] = field(default_factory=list)
    failed_images: List[str] = field(default_factory=list)
    board_config: Optional[Dict[str, Any]] = None
    calibration_timestamp: Optional[str] = None
    opencv_version: Optional[str] = None
    
    def __post_init__(self):
        """Validate calibration result after initialization."""
        if self.camera_matrix.shape != (3, 3):
            raise ValueError("Camera matrix must be 3x3")
        
        if len(self.distortion_coefficients.shape) != 1:
            raise ValueError("Distortion coefficients must be 1D array")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            'camera_matrix': self.camera_matrix.tolist(),
            'distortion_coefficients': self.distortion_coefficients.tolist(),
            'reprojection_error': self.reprojection_error,
            'image_size': list(self.image_size),
            'successful_images': self.successful_images,
            'failed_images': self.failed_images,
            'board_config': self.board_config,
            'calibration_timestamp': self.calibration_timestamp,
            'opencv_version': self.opencv_version,
            'statistics': self.get_statistics()
        }
    
    def save(self, filepath: Path) -> None:
        """Save calibration results to JSON file."""
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)
    
    @classmethod
    def load(cls, filepath: Path) -> "CalibrationResult":
        """Load calibration results from JSON file."""
        filepath = Path(filepath)
        
        if not filepath.exists():
            raise FileNotFoundError(f"Calibration file not found: {filepath}")
        
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        return cls(
            camera_matrix=np.array(data['camera_matrix']),
            distortion_coefficients=np.array(data['distortion_coefficients']),
            reprojection_error=data['reprojection_error'],
            image_size=tuple(data['image_size']),
            successful_images=data.get('successful_images', []),
            failed_images=data.get('failed_images', []),
            board_config=data.get('board_config'),
            calibration_timestamp=data.get('calibration_timestamp'),
            opencv_version=data.get('opencv_version')
        )
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get calibration statistics."""
        total_images = len(self.successful_images) + len(self.failed_images)
        success_rate = len(self.successful_images) / total_images if total_images > 0 else 0
        
        # Extract camera parameters
        fx = self.camera_matrix[0, 0]
        fy = self.camera_matrix[1, 1]
        cx = self.camera_matrix[0, 2]
        cy = self.camera_matrix[1, 2]
        
        # Calculate field of view
        fov_x = 2 * np.arctan(self.image_size[0] / (2 * fx)) * 180 / np.pi
        fov_y = 2 * np.arctan(self.image_size[1] / (2 * fy)) * 180 / np.pi
        
        return {
            'total_images': total_images,
            'successful_detections': len(self.successful_images),
            'failed_detections': len(self.failed_images),
            'success_rate': success_rate,
            'focal_length_x': fx,
            'focal_length_y': fy,
            'principal_point_x': cx,
            'principal_point_y': cy,
            'field_of_view_x': fov_x,
            'field_of_view_y': fov_y,
            'aspect_ratio': fx / fy if fy != 0 else 1.0,
            'distortion_coefficients_count': len(self.distortion_coefficients)
        }
    
    def print_summary(self, console=None) -> None:
        """Print calibration results summary."""
        if console is None:
            # Use regular print if rich console not available
            self._print_summary_simple()
        else:
            self._print_summary_rich(console)
    
    def _print_summary_simple(self) -> None:
        """Print summary using standard print."""
        print("\n" + "="*60)
        print("CALIBRATION RESULTS SUMMARY")
        print("="*60)
        
        stats = self.get_statistics()
        
        print(f"Image Size: {self.image_size[0]}x{self.image_size[1]}")
        print(f"Reprojection Error: {self.reprojection_error:.4f} pixels")
        print(f"Success Rate: {stats['success_rate']:.2%}")
        print(f"Total Images: {stats['total_images']}")
        print(f"Successful: {stats['successful_detections']}")
        print(f"Failed: {stats['failed_detections']}")
        
        print(f"\nCamera Parameters:")
        print(f"  Focal Length (fx, fy): ({stats['focal_length_x']:.2f}, {stats['focal_length_y']:.2f}) pixels")
        print(f"  Principal Point (cx, cy): ({stats['principal_point_x']:.2f}, {stats['principal_point_y']:.2f}) pixels")
        print(f"  Field of View (H x V): {stats['field_of_view_x']:.1f}° x {stats['field_of_view_y']:.1f}°")
        print(f"  Aspect Ratio: {stats['aspect_ratio']:.4f}")
        
        print(f"\nDistortion Coefficients ({len(self.distortion_coefficients)}):")
        for i, coeff in enumerate(self.distortion_coefficients):
            print(f"  k{i+1}: {coeff:.6f}")
        
        print("="*60)
    
    def _print_summary_rich(self, console) -> None:
        """Print summary using rich console."""
        from rich.table import Table
        from rich.panel import Panel
        
        stats = self.get_statistics()
        
        # Main statistics table
        table = Table(title="Calibration Results")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")
        
        table.add_row("Image Size", f"{self.image_size[0]}x{self.image_size[1]}")
        table.add_row("Reprojection Error", f"{self.reprojection_error:.4f} pixels")
        table.add_row("Success Rate", f"{stats['success_rate']:.2%}")
        table.add_row("Total Images", str(stats['total_images']))
        table.add_row("Successful", str(stats['successful_detections']))
        table.add_row("Failed", str(stats['failed_detections']))
        
        console.print(table)
        
        # Camera parameters table
        camera_table = Table(title="Camera Parameters")
        camera_table.add_column("Parameter", style="cyan")
        camera_table.add_column("Value", style="green")
        
        camera_table.add_row("Focal Length X", f"{stats['focal_length_x']:.2f} pixels")
        camera_table.add_row("Focal Length Y", f"{stats['focal_length_y']:.2f} pixels")
        camera_table.add_row("Principal Point X", f"{stats['principal_point_x']:.2f} pixels")
        camera_table.add_row("Principal Point Y", f"{stats['principal_point_y']:.2f} pixels")
        camera_table.add_row("Field of View X", f"{stats['field_of_view_x']:.1f}°")
        camera_table.add_row("Field of View Y", f"{stats['field_of_view_y']:.1f}°")
        camera_table.add_row("Aspect Ratio", f"{stats['aspect_ratio']:.4f}")
        
        console.print(camera_table)
        
        # Distortion coefficients
        if len(self.distortion_coefficients) > 0:
            dist_text = "\n".join([
                f"k{i+1}: {coeff:.6f}" 
                for i, coeff in enumerate(self.distortion_coefficients)
            ])
            console.print(Panel(dist_text, title="Distortion Coefficients"))
    
    def is_good_calibration(self) -> Tuple[bool, List[str]]:
        """
        Check if calibration meets quality criteria.
        
        Returns:
            Tuple of (is_good, issues_list)
        """
        issues = []
        
        # Check reprojection error
        if self.reprojection_error > 1.0:
            issues.append(f"High reprojection error: {self.reprojection_error:.3f} pixels")
        
        # Check number of successful images
        if len(self.successful_images) < 10:
            issues.append(f"Few successful images: {len(self.successful_images)}")
        
        # Check success rate
        stats = self.get_statistics()
        if stats['success_rate'] < 0.7:
            issues.append(f"Low success rate: {stats['success_rate']:.2%}")
        
        # Check aspect ratio
        if abs(stats['aspect_ratio'] - 1.0) > 0.1:
            issues.append(f"Unusual aspect ratio: {stats['aspect_ratio']:.3f}")
        
        # Check principal point (should be near image center)
        center_x, center_y = self.image_size[0] / 2, self.image_size[1] / 2
        pp_x, pp_y = stats['principal_point_x'], stats['principal_point_y']
        
        if abs(pp_x - center_x) > self.image_size[0] * 0.1:
            issues.append(f"Principal point X far from center: {pp_x:.1f} vs {center_x:.1f}")
        
        if abs(pp_y - center_y) > self.image_size[1] * 0.1:
            issues.append(f"Principal point Y far from center: {pp_y:.1f} vs {center_y:.1f}")
        
        return len(issues) == 0, issues
"""Board configuration module."""

import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, Any, Optional


@dataclass
class CharucoBoardConfig:
    """Configuration for CharuCo board generation."""
    
    squares_x: int = 7
    squares_y: int = 5
    square_length: float = 0.04
    marker_length: float = 0.02
    dictionary: str = "DICT_6X6_250"
    margins: float = 0.01
    dpi: int = 300
    
    def __post_init__(self):
        """Validate configuration after initialization."""
        self._validate()
    
    def _validate(self):
        """Validate configuration parameters."""
        if self.squares_x < 2 or self.squares_y < 2:
            raise ValueError("Board must have at least 2x2 squares")
        
        if self.marker_length >= self.square_length:
            raise ValueError("Marker length must be less than square length")
        
        if self.square_length <= 0 or self.marker_length <= 0:
            raise ValueError("Square and marker lengths must be positive")
        
        if self.dpi < 72 or self.dpi > 1200:
            raise ValueError("DPI must be between 72 and 1200")
        
        if self.margins < 0:
            raise ValueError("Margins must be non-negative")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CharucoBoardConfig":
        """Create configuration from dictionary."""
        return cls(**data)
    
    def save(self, filepath: Path) -> None:
        """Save configuration to JSON file."""
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)
    
    @classmethod
    def load(cls, filepath: Path) -> "CharucoBoardConfig":
        """Load configuration from JSON file."""
        filepath = Path(filepath)
        
        if not filepath.exists():
            raise FileNotFoundError(f"Configuration file not found: {filepath}")
        
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        return cls.from_dict(data)
    
    def get_total_markers(self) -> int:
        """Calculate total number of markers needed."""
        return ((self.squares_x - 1) * (self.squares_y - 1)) // 2
    
    def get_total_corners(self) -> int:
        """Calculate total number of corners."""
        return (self.squares_x - 1) * (self.squares_y - 1)
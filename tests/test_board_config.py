"""Tests for board configuration."""

import pytest
import tempfile
from pathlib import Path

from charuco_calibration.config.board_config import CharucoBoardConfig


class TestCharucoBoardConfig:
    """Test cases for CharucoBoardConfig."""

    def test_default_config(self):
        """Test default configuration values."""
        config = CharucoBoardConfig()
        
        assert config.squares_x == 7
        assert config.squares_y == 5
        assert config.square_length == 0.04
        assert config.marker_length == 0.02
        assert config.dictionary == "DICT_6X6_250"
        assert config.margins == 0.01
        assert config.dpi == 300

    def test_custom_config(self):
        """Test custom configuration values."""
        config = CharucoBoardConfig(
            squares_x=10,
            squares_y=8,
            square_length=0.05,
            marker_length=0.03,
            dictionary="DICT_5X5_100",
            margins=0.02,
            dpi=600
        )
        
        assert config.squares_x == 10
        assert config.squares_y == 8
        assert config.square_length == 0.05
        assert config.marker_length == 0.03
        assert config.dictionary == "DICT_5X5_100"
        assert config.margins == 0.02
        assert config.dpi == 600

    def test_validation_errors(self):
        """Test configuration validation."""
        # Test minimum squares
        with pytest.raises(ValueError, match="at least 2x2 squares"):
            CharucoBoardConfig(squares_x=1, squares_y=5)
        
        with pytest.raises(ValueError, match="at least 2x2 squares"):
            CharucoBoardConfig(squares_x=5, squares_y=1)
        
        # Test marker vs square size
        with pytest.raises(ValueError, match="Marker length must be less than square length"):
            CharucoBoardConfig(square_length=0.02, marker_length=0.03)
        
        # Test positive values
        with pytest.raises(ValueError, match="must be positive"):
            CharucoBoardConfig(square_length=-0.01)
        
        with pytest.raises(ValueError, match="must be positive"):
            CharucoBoardConfig(marker_length=-0.01)
        
        # Test DPI range
        with pytest.raises(ValueError, match="DPI must be between"):
            CharucoBoardConfig(dpi=50)
        
        with pytest.raises(ValueError, match="DPI must be between"):
            CharucoBoardConfig(dpi=2000)
        
        # Test margins
        with pytest.raises(ValueError, match="Margins must be non-negative"):
            CharucoBoardConfig(margins=-0.01)

    def test_marker_calculation(self):
        """Test marker and corner calculations."""
        config = CharucoBoardConfig(squares_x=8, squares_y=6)
        
        assert config.get_total_markers() == 21  # ((8-1)*(6-1))//2
        assert config.get_total_corners() == 35  # (8-1)*(6-1)

    def test_save_and_load(self):
        """Test saving and loading configuration."""
        config = CharucoBoardConfig(
            squares_x=12,
            squares_y=9,
            square_length=0.03,
            dictionary="DICT_4X4_250"
        )
        
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "test_config.json"
            
            # Save configuration
            config.save(config_path)
            assert config_path.exists()
            
            # Load configuration
            loaded_config = CharucoBoardConfig.load(config_path)
            
            assert loaded_config.squares_x == config.squares_x
            assert loaded_config.squares_y == config.squares_y
            assert loaded_config.square_length == config.square_length
            assert loaded_config.dictionary == config.dictionary

    def test_to_dict_from_dict(self):
        """Test dictionary conversion."""
        config = CharucoBoardConfig(squares_x=6, squares_y=4)
        
        # Convert to dict
        config_dict = config.to_dict()
        assert isinstance(config_dict, dict)
        assert config_dict['squares_x'] == 6
        assert config_dict['squares_y'] == 4
        
        # Create from dict
        new_config = CharucoBoardConfig.from_dict(config_dict)
        assert new_config.squares_x == config.squares_x
        assert new_config.squares_y == config.squares_y

    def test_load_nonexistent_file(self):
        """Test loading from non-existent file."""
        with pytest.raises(FileNotFoundError):
            CharucoBoardConfig.load(Path("nonexistent.json"))

    @pytest.mark.parametrize("squares_x,squares_y,expected_markers", [
        (3, 3, 1),
        (4, 4, 4),
        (5, 5, 8),
        (7, 5, 12),
        (10, 8, 28),
    ])
    def test_marker_counts(self, squares_x, squares_y, expected_markers):
        """Test marker count calculation for various board sizes."""
        config = CharucoBoardConfig(squares_x=squares_x, squares_y=squares_y)
        assert config.get_total_markers() == expected_markers
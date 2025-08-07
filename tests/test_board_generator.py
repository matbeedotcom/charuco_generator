"""Tests for board generator."""

import pytest
import numpy as np
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock

from charuco_calibration.config.board_config import CharucoBoardConfig
from charuco_calibration.core.board_generator import CharucoBoardGenerator


class TestCharucoBoardGenerator:
    """Test cases for CharucoBoardGenerator."""

    def test_initialization_standard_board(self):
        """Test generator initialization with standard board."""
        config = CharucoBoardConfig(squares_x=7, squares_y=5)
        generator = CharucoBoardGenerator(config, auto_select_dict=False)
        
        assert generator.config == config
        assert not generator.is_oversized
        assert not generator.allow_id_reuse
        assert generator.board is not None

    def test_initialization_oversized_board(self):
        """Test generator initialization with oversized board."""
        config = CharucoBoardConfig(squares_x=80, squares_y=60)
        
        with patch('charuco_calibration.core.board_generator.logger') as mock_logger:
            generator = CharucoBoardGenerator(config, auto_select_dict=True)
        
        assert generator.is_oversized
        assert generator.allow_id_reuse
        assert generator.max_marker_id == 1024
        assert generator.config.dictionary == "DICT_ARUCO_ORIGINAL"

    def test_auto_dict_selection(self):
        """Test automatic dictionary selection."""
        # Small board should use smaller dictionary
        config = CharucoBoardConfig(squares_x=5, squares_y=4)
        generator = CharucoBoardGenerator(config, auto_select_dict=True)
        assert "DICT_4X4_50" in generator.config.dictionary or "DICT_5X5_50" in generator.config.dictionary
        
        # Medium board should use medium dictionary
        config = CharucoBoardConfig(squares_x=15, squares_y=12)
        generator = CharucoBoardGenerator(config, auto_select_dict=True)
        assert "250" in generator.config.dictionary or "100" in generator.config.dictionary

    def test_generate_board_image(self):
        """Test board image generation."""
        config = CharucoBoardConfig(squares_x=6, squares_y=4)
        generator = CharucoBoardGenerator(config, auto_select_dict=False)
        
        # Test with default size
        board_image = generator.generate_board_image()
        assert isinstance(board_image, np.ndarray)
        assert len(board_image.shape) == 2  # Grayscale
        assert board_image.dtype == np.uint8
        
        # Test with custom size
        board_image = generator.generate_board_image((800, 600))
        assert board_image.shape[1] >= 800  # Width (including margins)
        assert board_image.shape[0] >= 600  # Height (including margins)

    def test_oversized_board_generation(self):
        """Test oversized board image generation."""
        config = CharucoBoardConfig(squares_x=50, squares_y=40)
        
        with patch('charuco_calibration.core.board_generator.logger'):
            generator = CharucoBoardGenerator(config, auto_select_dict=True)
        
        # Should be oversized
        assert generator.is_oversized
        
        # Generate image
        board_image = generator.generate_board_image((1000, 800))
        assert isinstance(board_image, np.ndarray)
        assert board_image.shape[1] >= 1000
        assert board_image.shape[0] >= 800

    @patch('cv2.imwrite')
    def test_save_board_image(self, mock_imwrite):
        """Test saving board image."""
        config = CharucoBoardConfig()
        generator = CharucoBoardGenerator(config, auto_select_dict=False)
        
        with tempfile.TemporaryDirectory() as temp_dir:
            filepath = Path(temp_dir) / "test_board.png"
            generator.save_board_image(filepath)
            
            mock_imwrite.assert_called_once()
            args = mock_imwrite.call_args[0]
            assert str(filepath) == args[0]

    @patch('matplotlib.pyplot.figure')
    @patch('charuco_calibration.core.board_generator.PdfPages')
    def test_save_board_pdf(self, mock_pdf_pages, mock_figure):
        """Test saving board as PDF."""
        config = CharucoBoardConfig()
        generator = CharucoBoardGenerator(config, auto_select_dict=False)
        
        with tempfile.TemporaryDirectory() as temp_dir:
            filepath = Path(temp_dir) / "test_board.pdf"
            generator.save_board_pdf(filepath)
            
            mock_pdf_pages.assert_called_once_with(str(filepath))

    def test_get_board_info_standard(self):
        """Test board info for standard board."""
        config = CharucoBoardConfig(squares_x=8, squares_y=6)
        generator = CharucoBoardGenerator(config, auto_select_dict=False)
        
        info = generator.get_board_info()
        
        assert info['squares_x'] == 8
        assert info['squares_y'] == 6
        assert info['total_corners'] == 35
        assert info['total_markers'] == 21
        assert 'oversized' not in info

    def test_get_board_info_oversized(self):
        """Test board info for oversized board."""
        config = CharucoBoardConfig(squares_x=50, squares_y=40)
        
        with patch('charuco_calibration.core.board_generator.logger'):
            generator = CharucoBoardGenerator(config, auto_select_dict=True)
        
        info = generator.get_board_info()
        
        assert info['oversized'] is True
        assert info['unique_ids'] == 1024
        assert info['id_reuse_cycles'] > 1

    def test_dict_metadata_consistency(self):
        """Test that dictionary metadata is consistent."""
        # All dictionaries in ARUCO_DICTS should have metadata
        for dict_name in CharucoBoardGenerator.ARUCO_DICTS.keys():
            found = False
            for name, count, bits in CharucoBoardGenerator.DICT_METADATA:
                if name == dict_name:
                    found = True
                    break
            assert found, f"No metadata found for {dict_name}"

    def test_invalid_dictionary(self):
        """Test handling of invalid dictionary."""
        config = CharucoBoardConfig(dictionary="INVALID_DICT")
        
        with pytest.raises(ValueError, match="Unknown dictionary"):
            CharucoBoardGenerator(config, auto_select_dict=False)

    def test_calculate_image_size(self):
        """Test image size calculation."""
        config = CharucoBoardConfig(
            squares_x=10,
            squares_y=8,
            square_length=0.05,  # 50mm squares
            margins=0.01,  # 10mm margins
            dpi=300
        )
        generator = CharucoBoardGenerator(config, auto_select_dict=False)
        
        width, height = generator._calculate_image_size()
        
        # Expected physical size: 10*50mm + 2*10mm = 520mm = 0.52m
        # At 300 DPI: 0.52m / 0.0254m_per_inch * 300 DPI ≈ 6142 pixels
        assert abs(width - 6142) < 100  # Allow some tolerance
        
        # Expected physical size: 8*50mm + 2*10mm = 420mm = 0.42m
        # At 300 DPI: 0.42m / 0.0254m_per_inch * 300 DPI ≈ 4961 pixels
        assert abs(height - 4961) < 100  # Allow some tolerance

    @pytest.mark.parametrize("squares_x,squares_y,should_be_oversized", [
        (7, 5, False),
        (20, 15, False),
        (45, 35, False),
        (50, 40, True),
        (80, 60, True),
    ])
    def test_oversized_detection(self, squares_x, squares_y, should_be_oversized):
        """Test oversized board detection for various sizes."""
        config = CharucoBoardConfig(squares_x=squares_x, squares_y=squares_y)
        
        with patch('charuco_calibration.core.board_generator.logger'):
            generator = CharucoBoardGenerator(config, auto_select_dict=True)
        
        assert generator.is_oversized == should_be_oversized
# CharuCo Camera Calibration - Production Ready

A professional-grade camera calibration tool using CharuCo (Chessboard + ArUco) boards with production-ready deployment capabilities.

![Python](https://img.shields.io/badge/python-3.8%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Docker](https://img.shields.io/badge/docker-supported-blue)

## 🚀 Features

- **Dynamic CharuCo Board Generation**: Automatically sized boards with intelligent dictionary selection
- **Oversized Board Support**: Handles boards larger than standard ArUco dictionary limits (>1024 markers)
- **Professional CLI Tools**: Production-ready command-line interfaces with rich terminal UI
- **Live Camera Capture**: Real-time board detection with auto-capture functionality
- **Comprehensive Calibration**: Full camera calibration with quality assessment
- **Multiple Output Formats**: JSON, YAML, XML support for calibration results
- **Docker Support**: Multi-stage builds for development, production, and GPU environments
- **Type Safety**: Full type annotations and comprehensive error handling
- **Logging & Monitoring**: Structured logging with session tracking and metrics

## 📦 Installation

### From Source
```bash
git clone https://github.com/your-repo/charuco-calibration.git
cd charuco-calibration
pip install -e .
```

### Development Installation
```bash
git clone https://github.com/your-repo/charuco-calibration.git
cd charuco-calibration
make install-dev
make dev-setup
```

### Docker Installation
```bash
# Pull and run production image
docker pull charuco-calibration:latest
docker run -it --rm charuco-calibration:latest

# Or use docker-compose
docker-compose up charuco-calibration
```

## 🛠 Quick Start

### Generate CharuCo Board
```bash
# Basic board generation
charuco-generate --squares-x 8 --squares-y 6 --output board.png --pdf

# Large board (automatic dictionary selection)
charuco-generate --squares-x 50 --squares-y 40 --output large_board.png

# Custom configuration
charuco-generate \
  --squares-x 12 --squares-y 9 \
  --square-length 0.03 \
  --marker-length 0.02 \
  --dpi 600 \
  --output high_res_board.png \
  --save-config my_config.json
```

### Live Camera Calibration
```bash
# Interactive capture with auto-detection
charuco-capture \
  --board-config my_config.json \
  --camera 0 \
  --target-images 20 \
  --auto-capture

# Manual capture mode
charuco-capture \
  --board-config my_config.json \
  --output-dir ./calibration_images
```

### Calibrate Camera
```bash
# Calibrate from image directory
charuco-calibrate \
  ./calibration_images \
  --board-config my_config.json \
  --output calibration_result.json \
  --format json

# With visualization and undistortion test
charuco-calibrate \
  ./calibration_images \
  --board-config my_config.json \
  --visualize \
  --undistort test_image.jpg
```

## 📁 Project Structure

```
charuco-calibration/
├── charuco_calibration/          # Main package
│   ├── core/                     # Core functionality
│   │   ├── board_generator.py    # Board generation
│   │   ├── calibrator.py         # Camera calibration
│   │   ├── capture.py            # Live capture
│   │   └── models.py             # Data models
│   ├── cli/                      # Command-line interfaces
│   │   ├── generate.py           # Board generation CLI
│   │   ├── calibrate.py          # Calibration CLI
│   │   └── capture.py            # Capture CLI
│   ├── config/                   # Configuration
│   │   ├── board_config.py       # Board configuration
│   │   └── calibration_config.py # Calibration settings
│   └── utils/                    # Utilities
│       ├── logger.py             # Logging utilities
│       ├── file_utils.py         # File operations
│       └── visualization.py      # Visualization helpers
├── tests/                        # Test suite
├── data/                         # Data directories
│   ├── boards/                   # Generated boards
│   ├── calibrations/             # Calibration results
│   └── images/                   # Captured images
├── docker-compose.yml            # Docker orchestration
├── Dockerfile                    # Multi-stage Docker build
└── Makefile                      # Development commands
```

## 🧪 Development

### Setup Development Environment
```bash
# Install development dependencies
make install-dev

# Setup pre-commit hooks
make dev-setup

# Run all checks
make check-all
```

### Testing
```bash
# Run full test suite
make test

# Run integration tests
python -m pytest tests/test_integration.py -v

# Quick tests
make test-fast
```

### Docker Development
```bash
# Start development container
docker-compose up charuco-dev

# Start with Jupyter
docker-compose up jupyter
```

## 🔧 Configuration

### Board Configuration
```json
{
  "squares_x": 8,
  "squares_y": 6,
  "square_length": 0.025,
  "marker_length": 0.018,
  "dictionary": "DICT_6X6_250",
  "margins": 0.015,
  "dpi": 300
}
```

### Calibration Configuration
```json
{
  "fix_aspect_ratio": true,
  "zero_tangent_dist": false,
  "min_corners_detection": 4,
  "target_images": 20,
  "camera_width": 1920,
  "camera_height": 1080
}
```

## 📊 API Usage

```python
from charuco_calibration import (
    CharucoBoardConfig, 
    CharucoBoardGenerator,
    CameraCalibrator,
    LiveCaptureCalibration
)

# Create board configuration
config = CharucoBoardConfig(
    squares_x=10, 
    squares_y=8,
    square_length=0.03
)

# Generate board
generator = CharucoBoardGenerator(config)
generator.save_board_image("my_board.png")
generator.save_board_pdf("my_board.pdf")

# Calibrate camera
calibrator = CameraCalibrator(config)
result = calibrator.calibrate_from_directory("./images")

# Check calibration quality
is_good, issues = result.is_good_calibration()
if is_good:
    print("Calibration successful!")
    result.save("calibration.json")
else:
    print(f"Calibration issues: {issues}")
```

## ⚙️ Advanced Features

### Oversized Boards
The system automatically handles boards requiring more markers than available in standard ArUco dictionaries by cycling marker IDs:

```bash
# This will automatically use ID cycling for 2330 markers
charuco-generate --squares-x 80 --squares-y 60 --output huge_board.png
```

### Quality Assessment
```python
# Automatic calibration quality checking
result = calibrator.calibrate_from_directory("./images")
is_good, issues = result.is_good_calibration()

if not is_good:
    for issue in issues:
        print(f"Warning: {issue}")
```

### Multiple Output Formats
```bash
# JSON format (default)
charuco-calibrate ./images --board-config config.json --format json

# YAML format
charuco-calibrate ./images --board-config config.json --format yaml

# OpenCV XML format
charuco-calibrate ./images --board-config config.json --format xml
```

## 📈 Board Size Guidelines

| Board Size | Total Markers | Dictionary Used | Use Case |
|------------|---------------|-----------------|----------|
| 7x5        | 12           | DICT_6X6_50     | Small objects, close-range |
| 10x8       | 28           | DICT_6X6_100    | Standard calibration |
| 15x12      | 77           | DICT_6X6_250    | High precision |
| 25x20      | 228          | DICT_6X6_1000   | Large field of view |
| 50x40      | 955          | DICT_ARUCO_ORIGINAL | Very large applications |
| 80x60      | 2330         | DICT_ARUCO_ORIGINAL (cycled) | Maximum size |

## 🔍 Troubleshooting

### Common Issues

1. **Camera not detected**
   ```bash
   # List available cameras (Linux)
   v4l2-ctl --list-devices
   
   # Try different camera indices
   charuco-capture --camera 1 --board-config config.json
   ```

2. **Board detection fails**
   - Ensure good lighting and avoid shadows
   - Check board is flat and unwarped
   - Verify board configuration matches printed board
   - Try different camera angles

3. **Poor calibration results**
   - Capture more images (minimum 15-20)
   - Ensure variety in board positions and angles
   - Check for motion blur
   - Verify board quality and mounting

### Docker Issues
```bash
# Permission issues
sudo usermod -aG docker $USER

# X11 forwarding for GUI
xhost +local:docker
```

## 🎯 Live Capture Controls

During live capture mode:
- **SPACE** - Manually capture image
- **C** - Toggle auto-capture mode  
- **R** - Reset captured images
- **S** - Start calibration with captured images
- **Q/ESC** - Quit application

## 📝 Calibration Results

The system provides comprehensive calibration metrics:
- Camera matrix (fx, fy, cx, cy)
- Distortion coefficients (k1, k2, p1, p2, k3, ...)
- Reprojection error in pixels
- Field of view (horizontal and vertical)
- Success rate and image statistics
- Quality assessment with specific recommendations

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes and add tests
4. Run the test suite: `make test`
5. Commit your changes: `git commit -m 'Add amazing feature'`
6. Push to the branch: `git push origin feature/amazing-feature`
7. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- OpenCV team for computer vision tools
- ArUco library developers  
- CharuCo board concept contributors
- The computer vision community

---

**Made with ❤️ for professional computer vision applications**
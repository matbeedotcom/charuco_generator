# CharuCo Camera Calibration - Production Ready

A professional-grade camera calibration tool using CharuCo (Chessboard + ArUco) boards with production-ready deployment capabilities.

![CI/CD](https://github.com/charuco-calibration/charuco-calibration/workflows/CI%2FCD%20Pipeline/badge.svg)
![Coverage](https://codecov.io/gh/charuco-calibration/charuco-calibration/branch/main/graph/badge.svg)
![Python](https://img.shields.io/badge/python-3.8%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Docker](https://img.shields.io/badge/docker-supported-blue)

## 🚀 Features

- **Dynamic CharuCo Board Generation**: Automatically sized boards with intelligent dictionary selection
- **Oversized Board Support**: Handles boards larger than standard ArUco dictionary limits
- **Professional CLI Tools**: Production-ready command-line interfaces
- **Docker Support**: Multi-stage builds for development, production, and GPU environments
- **Comprehensive Testing**: Unit tests, integration tests, and benchmarking
- **CI/CD Pipeline**: Automated testing, security scanning, and deployment
- **Type Safety**: Full type annotations and mypy checking
- **Logging & Monitoring**: Structured logging with session tracking
- **Multiple Output Formats**: JSON, YAML, XML support for calibration results

## 📦 Installation

### From PyPI (Recommended)
```bash
pip install charuco-calibration
```

### From Source
```bash
git clone https://github.com/charuco-calibration/charuco-calibration.git
cd charuco-calibration
pip install -e .
```

### Development Installation
```bash
git clone https://github.com/charuco-calibration/charuco-calibration.git
cd charuco-calibration
make install-dev
make dev-setup
```

## 🐳 Docker Usage

### Production Container
```bash
# Pull and run production image
docker pull charuco-calibration/charuco-calibration:latest
docker run -it --rm \
  -v $(pwd)/data:/home/charuco/data \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  -e DISPLAY=$DISPLAY \
  charuco-calibration/charuco-calibration:latest

# Or use docker-compose
docker-compose up charuco-calibration
```

### Development Environment
```bash
# Start development container with Jupyter
docker-compose up jupyter

# Or interactive development
docker-compose up charuco-dev
```

### GPU Support
```bash
# For systems with NVIDIA GPU
docker-compose up charuco-gpu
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
├── docs/                         # Documentation
├── examples/                     # Usage examples
├── scripts/                      # Utility scripts
├── data/                         # Data directories
├── docker-compose.yml            # Docker orchestration
├── Dockerfile                    # Multi-stage Docker build
├── Makefile                      # Development commands
└── .github/workflows/            # CI/CD pipelines
```

## 🧪 Development Workflow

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

# Quick tests
make test-fast

# Run specific test
pytest tests/test_board_generator.py -v

# Benchmarking
make benchmark
```

### Code Quality
```bash
# Format code
make format

# Lint code
make lint

# Type checking
make type-check

# Security scan
make security
```

### Building and Distribution
```bash
# Clean build artifacts
make clean

# Build package
make build

# Build Docker images
make docker

# Release to PyPI
make release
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

## 🎯 Production Features

### Monitoring and Logging
- Structured JSON logging
- Session tracking with metrics
- Performance monitoring
- Error reporting with context

### Error Handling
- Comprehensive error messages
- Graceful fallback mechanisms
- Validation at all input points
- Recovery suggestions

### Security
- Input sanitization
- Safe file operations
- Docker security best practices
- Dependency vulnerability scanning

### Performance
- Efficient memory usage
- Parallel processing where applicable
- Optimized OpenCV operations
- Benchmarking and profiling

### Reliability
- Extensive test coverage (>90%)
- Integration testing
- Docker health checks
- Graceful shutdown handling

## 📈 Benchmarks

| Board Size | Generation Time | Memory Usage | Dictionary |
|------------|----------------|--------------|------------|
| 7x5        | ~50ms         | 12MB         | DICT_6X6_250 |
| 15x12      | ~120ms        | 28MB         | DICT_6X6_1000 |
| 50x40      | ~800ms        | 156MB        | DICT_ARUCO_ORIGINAL (cycled) |

## 🔍 Troubleshooting

### Common Issues

1. **Camera not detected**
   ```bash
   # List available cameras
   v4l2-ctl --list-devices
   
   # Try different camera indices
   charuco-capture --camera 1
   ```

2. **Board detection fails**
   - Ensure good lighting
   - Check board is flat and unwarped
   - Verify board configuration matches printed board

3. **Docker permission issues**
   ```bash
   # Add user to docker group
   sudo usermod -aG docker $USER
   
   # For X11 forwarding
   xhost +local:docker
   ```

### Debugging
```bash
# Enable verbose logging
charuco-generate --verbose

# Run with debug logging
PYTHONPATH=. python -c "
import logging
logging.basicConfig(level=logging.DEBUG)
# your code here
"
```

## 📝 Documentation

- [API Reference](docs/api.md)
- [CLI Reference](docs/cli.md)
- [Docker Guide](docs/docker.md)
- [Development Guide](docs/development.md)
- [Deployment Guide](docs/deployment.md)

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

**Made with ❤️ for the computer vision community**
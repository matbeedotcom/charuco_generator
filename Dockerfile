# Multi-stage build for production-ready CharuCo calibration tool
FROM python:3.10-slim as builder

# Install system dependencies for building
RUN apt-get update && apt-get install -y \
    build-essential \
    cmake \
    pkg-config \
    libgtk-3-dev \
    libavcodec-dev \
    libavformat-dev \
    libswscale-dev \
    libv4l-dev \
    libxvidcore-dev \
    libx264-dev \
    libjpeg-dev \
    libpng-dev \
    libtiff-dev \
    gfortran \
    openexr \
    libatlas-base-dev \
    python3-dev \
    python3-numpy \
    && rm -rf /var/lib/apt/lists/*

# Create virtual environment
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy requirements and install Python dependencies
COPY requirements.txt pyproject.toml setup.py ./
COPY charuco_calibration/ ./charuco_calibration/
COPY README.md ./

# Install the package and dependencies
RUN pip install --no-cache-dir --upgrade pip wheel
RUN pip install --no-cache-dir -e .

# Production stage
FROM python:3.10-slim as production

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libgtk-3-0 \
    libavcodec58 \
    libavformat58 \
    libswscale5 \
    libv4l-0 \
    libxvidcore4 \
    libx264-160 \
    libjpeg62-turbo \
    libpng16-16 \
    libtiff5 \
    libopenexr24 \
    libatlas3-base \
    && rm -rf /var/lib/apt/lists/*

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Create non-root user
RUN useradd --create-home --shell /bin/bash charuco
USER charuco
WORKDIR /home/charuco

# Create directories for data
RUN mkdir -p data/{boards,calibrations,images} logs

# Set environment variables
ENV PYTHONPATH="/home/charuco:$PYTHONPATH"
ENV DISPLAY=:0

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import charuco_calibration; print('OK')" || exit 1

# Default command
CMD ["bash"]

# Development stage
FROM production as development

USER root

# Install development dependencies
RUN apt-get update && apt-get install -y \
    git \
    vim \
    wget \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install development Python packages
COPY --from=builder /opt/venv /opt/venv
RUN /opt/venv/bin/pip install --no-cache-dir \
    pytest \
    pytest-cov \
    black \
    isort \
    flake8 \
    mypy \
    jupyter \
    ipython

USER charuco

# Expose Jupyter port
EXPOSE 8888

# GPU support stage
FROM production as gpu

USER root

# Install CUDA runtime (adjust version as needed)
RUN apt-get update && apt-get install -y \
    wget \
    gnupg2 \
    && wget -qO - https://developer.download.nvidia.com/compute/cuda/repos/ubuntu20.04/x86_64/7fa2af80.pub | apt-key add - \
    && echo "deb https://developer.download.nvidia.com/compute/cuda/repos/ubuntu20.04/x86_64 /" > /etc/apt/sources.list.d/cuda.list \
    && apt-get update \
    && apt-get install -y \
        cuda-runtime-11-8 \
    && rm -rf /var/lib/apt/lists/*

# Install OpenCV with CUDA support
RUN /opt/venv/bin/pip uninstall -y opencv-python opencv-contrib-python
RUN /opt/venv/bin/pip install --no-cache-dir opencv-contrib-python-headless

USER charuco

# Set CUDA environment
ENV CUDA_VISIBLE_DEVICES=all
ENV NVIDIA_VISIBLE_DEVICES=all
ENV NVIDIA_DRIVER_CAPABILITIES=compute,utility
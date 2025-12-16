# Build OpenCV with CUDA support on Windows
# Requires: CMake, Visual Studio 2022, NVIDIA CUDA Toolkit 12.9

Write-Host "========================================"
Write-Host "OpenCV + CUDA Build Script for RTX 3050"
Write-Host "========================================"
Write-Host ""

# Check prerequisites
Write-Host "Checking prerequisites..."

$cmake = Get-Command cmake -ErrorAction SilentlyContinue
if (-not $cmake) {
    Write-Host "CMake not found. Install from: https://cmake.org/download/"
    exit 1
}
Write-Host "CMake found: $($cmake.Path)"

$cuda_path = "C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.1"
if (-not (Test-Path $cuda_path)) {
    Write-Host "CUDA Toolkit not found at $cuda_path"
    Write-Host "Download from: https://developer.nvidia.com/cuda-downloads"
    exit 1
}
Write-Host "CUDA Toolkit found: $cuda_path"

Write-Host ""
Write-Host "Starting OpenCV build process..."
Write-Host ""

# Create temp directory
$build_dir = "C:\temp\opencv-cuda-build"
if (Test-Path $build_dir) {
    Remove-Item -Recurse -Force $build_dir
}
New-Item -ItemType Directory -Path $build_dir | Out-Null
cd $build_dir

# Clone OpenCV
Write-Host "Cloning OpenCV repository..."
git clone https://github.com/opencv/opencv.git
cd opencv

# Create build directory
mkdir build
cd build

# Configure with CMake
Write-Host "Configuring CMake for RTX 3050 (CUDA 8.6)..."
Write-Host "This will take a few minutes..."
Write-Host ""

cmake -G "Visual Studio 17 2022" `
  -D CMAKE_BUILD_TYPE=Release `
  -D WITH_CUDA=ON `
  -D CUDA_ARCH_BIN=8.6 `
  -D CUDA_ARCH_PTX=8.6 `
  -D WITH_CUDNN=ON `
  -D OPENCV_DNN_CUDA=ON `
  -D CUDA_TOOLKIT_ROOT_DIR="$cuda_path" `
  -D CMAKE_INSTALL_PREFIX="C:\opencv-cuda" `
  -D BUILD_TESTS=OFF `
  -D BUILD_PERF_TESTS=OFF `
  ..

if ($LASTEXITCODE -ne 0) {
    Write-Host "CMake configuration failed!"
    exit 1
}

Write-Host ""
Write-Host "Building OpenCV with CUDA (this takes 30-60 minutes)..."
Write-Host "Compiling..."
Write-Host ""

cmake --build . --config Release -j8

if ($LASTEXITCODE -ne 0) {
    Write-Host "Build failed!"
    exit 1
}

Write-Host ""
Write-Host "Installing OpenCV..."
cmake --install . --config Release

Write-Host ""
Write-Host "========================================"
Write-Host "Build complete!"
Write-Host "========================================"
Write-Host ""
Write-Host "Next steps:"
Write-Host "1. pip uninstall opencv-python opencv-contrib-python -y"
Write-Host "2. pip install C:\opencv-cuda\lib\python3.9\site-packages"
Write-Host "3. python diagnose_cuda.py"
Write-Host ""

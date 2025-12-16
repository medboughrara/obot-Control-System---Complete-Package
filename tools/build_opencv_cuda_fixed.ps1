# OpenCV CUDA Build for RTX 3050 - Fixed CMake Script
# This version fixes the CMake path issue by using forward slashes

param(
    [string]$BuildDir = "C:\temp\opencv-cuda-build-fixed"
)

# Function to print headers
function Print-Header($text) {
    Write-Host "`n========================================" -ForegroundColor Cyan
    Write-Host $text -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
}

Print-Header "OpenCV + CUDA Build for RTX 3050 (FIXED)"

# Check prerequisites
Print-Header "Checking prerequisites..."

if (-not (Get-Command cmake -ErrorAction SilentlyContinue)) {
    Write-Host "✗ CMake not found" -ForegroundColor Red
    exit 1
}
Write-Host "✓ CMake found: $(Get-Command cmake | Select-Object -ExpandProperty Source)" -ForegroundColor Green

$cudaPath = "C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.1"
if (-not (Test-Path $cudaPath)) {
    Write-Host "✗ CUDA Toolkit not found at $cudaPath" -ForegroundColor Red
    exit 1
}
Write-Host "✓ CUDA Toolkit found: $cudaPath" -ForegroundColor Green

Print-Header "Preparing build directory"

if (Test-Path $BuildDir) {
    Write-Host "Removing existing build directory..."
    Remove-Item -Recurse -Force $BuildDir
}
New-Item -ItemType Directory -Path $BuildDir | Out-Null
Set-Location $BuildDir

Print-Header "Cloning OpenCV"
git clone https://github.com/opencv/opencv.git --depth 1 --branch 4.8.1

Set-Location opencv
New-Item -ItemType Directory -Path build | Out-Null
Set-Location build

Print-Header "Configuring CMake for RTX 3050"

# Use forward slashes for CUDA paths (CMake requirement)
$cudaPathForward = $cudaPath -replace "\\", "/"

# Run CMake with correct paths
cmake.exe -G "Visual Studio 17 2022" `
          -A x64 `
          -D CMAKE_BUILD_TYPE=Release `
          -D WITH_CUDA=ON `
          -D WITH_CUDNN=OFF `
          -D CUDA_ARCH_BIN=8.6 `
          -D CUDA_TOOLKIT_ROOT_DIR="$cudaPathForward" `
          -D CMAKE_CUDA_COMPILER="$cudaPathForward/bin/nvcc.exe" `
          -D BUILD_PYTHON_SUPPORT=ON `
          -D PYTHON3_EXECUTABLE="$env:VIRTUAL_ENV\Scripts\python.exe" `
          -D PYTHON3_INCLUDE_DIR="$env:VIRTUAL_ENV\include" `
          -D PYTHON3_LIBRARY="$env:VIRTUAL_ENV\libs\python39.lib" `
          -D OPENCV_PYTHON3_INSTALL_PATH="$env:VIRTUAL_ENV\Lib\site-packages" `
          ..

if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ CMake configuration failed!" -ForegroundColor Red
    Write-Host "Try the manual steps:" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "1. Download CUDA 12.1 with cuDNN"
    Write-Host "2. Install Visual Studio 2022 with C++ support"
    Write-Host "3. Or use CPU fallback for now"
    exit 1
}

Print-Header "Building OpenCV (This takes 30-60 minutes)"

cmake.exe --build . --config Release --parallel 4

if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Build failed!" -ForegroundColor Red
    exit 1
}

Print-Header "Installing OpenCV"

cmake.exe --install . --prefix "$env:VIRTUAL_ENV"

Print-Header "Verifying Installation"

cd $env:VIRTUAL_ENV
python -c "import cv2; print(f'✓ OpenCV {cv2.__version__} installed'); print(f'✓ CUDA Devices: {cv2.cuda.getCudaEnabledDeviceCount()}')"

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n✓ OpenCV with CUDA successfully installed!" -ForegroundColor Green
    Write-Host "You can now run: python main_controller.py" -ForegroundColor Green
} else {
    Write-Host "`n✗ Installation verification failed" -ForegroundColor Red
}

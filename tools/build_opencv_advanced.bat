
REM Build OpenCV with CUDA for RTX 3050
REM This takes 30-60 minutes

cd C:\temp\opencv-cuda-build\opencv\build

REM Run CMake with corrected paths (forward slashes for CMake)
cmake .. ^
  -G "Visual Studio 17 2022" ^
  -A x64 ^
  -D CMAKE_BUILD_TYPE=Release ^
  -D WITH_CUDA=ON ^
  -D CUDA_ARCH_BIN=8.6 ^
  -D WITH_CUDNN=OFF ^
  -D CUDA_TOOLKIT_ROOT_DIR="C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA/v12.1" ^
  -D CUDA_SDK_ROOT_DIR="C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA/v12.1" ^
  -D BUILD_PYTHON_SUPPORT=ON ^
  -D BUILD_SHARED_LIBS=ON ^
  -D OPENCV_PYTHON3_INSTALL_PATH="%VIRTUAL_ENV%/Lib/site-packages" ^
  -D PYTHON3_EXECUTABLE="%VIRTUAL_ENV%/Scripts/python.exe"

REM Build
cmake --build . --config Release --parallel 4

REM Install
cmake --install . --prefix C:/opencv_cuda_build

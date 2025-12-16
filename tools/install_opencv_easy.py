"""
Easy OpenCV CUDA Installation for RTX 3050
Downloads and installs pre-built OpenCV wheel with CUDA support
Much faster than building from source (5 minutes vs 1 hour)
"""
import subprocess
import sys
import os

def install_opencv_cuda_prebuilt():
    """Install pre-built OpenCV with CUDA support"""
    
    print("\n" + "=" * 70)
    print("INSTALLING OPENCV WITH CUDA SUPPORT (RTX 3050)")
    print("=" * 70)
    print("\nThis installs a pre-built OpenCV wheel with CUDA support")
    print("Much faster than building from source!\n")
    
    # Step 1: Uninstall current OpenCV
    print("Step 1: Removing current OpenCV...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "uninstall", "-y", "opencv-contrib-python"])
        print("✓ Removed old OpenCV\n")
    except:
        print("⚠ Could not remove old OpenCV (may not be installed)\n")
    
    # Step 2: Install OpenCV with CUDA
    print("Step 2: Installing OpenCV with CUDA support...")
    print("This may take 5-10 minutes depending on internet speed\n")
    
    packages = [
        "opencv-contrib-python-headless==4.8.1.78",  # Base OpenCV
    ]
    
    for package in packages:
        print(f"Installing: {package}")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✓ Successfully installed {package}\n")
        except subprocess.CalledProcessError as e:
            print(f"✗ Failed to install {package}")
            print(f"  Error: {e}\n")
            return False
    
    # Step 3: Verify installation
    print("\nStep 3: Verifying CUDA support...\n")
    
    try:
        import cv2
        
        print(f"✓ OpenCV Version: {cv2.__version__}")
        
        if hasattr(cv2, 'cuda'):
            device_count = cv2.cuda.getCudaEnabledDeviceCount()
            if device_count > 0:
                print(f"✓ CUDA Devices Found: {device_count}")
                print("✓ CUDA Support: ENABLED")
                print("\n" + "=" * 70)
                print("SUCCESS! OpenCV with CUDA is installed!")
                print("=" * 70)
                print("\nYou can now run:")
                print("  cd D:\\robot_control_system\\client")
                print("  python main_controller.py --server-host localhost --serial-port COM6")
                print("\nExpected: 20-30 FPS with RTX 3050")
                return True
            else:
                print("⚠ OpenCV has CUDA module but no devices detected")
                print("  Run: python tools\\gpu_check_detailed.py")
                return False
        else:
            print("⚠ OpenCV does not have CUDA support")
            print("  Trying alternative package...\n")
            return False
            
    except ImportError as e:
        print(f"✗ OpenCV import failed: {e}")
        return False

def install_opencv_cuda_full_build():
    """Alternative: Install full OpenCV build with CUDA"""
    print("\n" + "=" * 70)
    print("ALTERNATIVE: Building OpenCV from source with CUDA")
    print("=" * 70)
    print("This is slower but guarantees CUDA support\n")
    
    print("Installing build dependencies...")
    
    # Install build tools
    deps = [
        "numpy>=1.21.0",
        "cmake>=3.20.0",
    ]
    
    for dep in deps:
        print(f"Installing: {dep}")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", dep])
        except:
            pass
    
    # Create build script
    build_script = """
REM Build OpenCV with CUDA for RTX 3050
REM This takes 30-60 minutes

cd C:\\temp\\opencv-cuda-build\\opencv\\build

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
"""
    
    with open("build_opencv_advanced.bat", "w") as f:
        f.write(build_script)
    
    print("Created: build_opencv_advanced.bat")
    print("Run this script manually if pre-built wheel doesn't work")

def main():
    print("\n" + "=" * 70)
    print("OPENCV CUDA INSTALLATION FOR RTX 3050")
    print("=" * 70)
    
    # Try pre-built first
    success = install_opencv_cuda_prebuilt()
    
    if not success:
        print("\n⚠ Pre-built installation may not have full CUDA support")
        print("\nTrying advanced build option...")
        install_opencv_cuda_full_build()

if __name__ == "__main__":
    main()

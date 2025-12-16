"""
Diagnostic script to check CUDA, OpenCV, and GPU setup
"""
import sys
import platform

print("=" * 70)
print("CUDA & GPU Diagnostic Report")
print("=" * 70)
print(f"Python: {sys.version}")
print(f"OS: {platform.system()} {platform.release()}")
print()

# Check OpenCV
try:
    import cv2
    print(f"OpenCV version: {cv2.__version__}")
    
    # Check if OpenCV was built with CUDA
    backends = cv2.dnn.getAvailableBackends()
    print(f"Available DNN backends: {backends}")
    
    if cv2.dnn.DNN_BACKEND_CUDA in backends:
        print("✓ OpenCV compiled with CUDA support")
    else:
        print("✗ OpenCV NOT compiled with CUDA support (this is the problem!)")
    
    print()
except Exception as e:
    print(f"✗ OpenCV error: {e}")
    print()

# Check for CUDA module in OpenCV
try:
    import cv2
    if hasattr(cv2, 'cuda'):
        print("✓ OpenCV CUDA module available")
        try:
            device_count = cv2.cuda.getCudaEnabledDeviceCount()
            print(f"  CUDA-capable devices found: {device_count}")
            
            if device_count > 0:
                for i in range(device_count):
                    try:
                        cv2.cuda.setDevice(i)
                        props = cv2.cuda.getDeviceProperties(i)
                        print(f"  GPU {i}: {props}")
                    except Exception as e:
                        print(f"  GPU {i}: Error getting properties - {e}")
            else:
                print("  No CUDA devices detected")
        except Exception as e:
            print(f"  Error checking CUDA devices: {e}")
    else:
        print("✗ OpenCV CUDA module NOT available")
    print()
except Exception as e:
    print(f"✗ CUDA module check error: {e}")
    print()

# Check NVIDIA GPU driver
print("Checking NVIDIA GPU drivers...")
try:
    import subprocess
    result = subprocess.run(['nvidia-smi'], capture_output=True, text=True, timeout=5)
    if result.returncode == 0:
        print("✓ NVIDIA drivers installed")
        print("\nGPU Information:")
        print(result.stdout)
    else:
        print("✗ nvidia-smi not found or failed")
except FileNotFoundError:
    print("✗ nvidia-smi not found - NVIDIA drivers may not be installed")
except Exception as e:
    print(f"✗ Error checking NVIDIA drivers: {e}")

print()
print("=" * 70)
print("RECOMMENDATIONS FOR RTX 3050 (Compute 8.6):")
print("=" * 70)
print("""
Your RTX 3050 is detected by nvidia-smi but OpenCV can't find it.
This usually means OpenCV wasn't compiled with proper CUDA support.

RECOMMENDED SOLUTION - Build OpenCV from source:
=====================================================

1. Install CMake if you don't have it:
   choco install cmake (or download from cmake.org)

2. Clone and build OpenCV with CUDA:
   
   cd C:\\temp
   git clone https://github.com/opencv/opencv.git
   cd opencv
   mkdir build
   cd build
   
3. Configure with CMake (replace C:\\cuda with your CUDA path):
   
   cmake -G "Visual Studio 17 2022" ^
     -D CMAKE_BUILD_TYPE=Release ^
     -D WITH_CUDA=ON ^
     -D CUDA_ARCH_BIN=8.6 ^
     -D CUDA_ARCH_PTX=8.6 ^
     -D WITH_CUDNN=ON ^
     -D OPENCV_DNN_CUDA=ON ^
     -D CUDA_TOOLKIT_ROOT_DIR="C:\\Program Files\\NVIDIA GPU Computing Toolkit\\CUDA\\v12.9" ^
     -D CMAKE_INSTALL_PREFIX="C:\\opencv-cuda" ^
     ..

4. Build (takes 30-60 minutes):
   cmake --build . --config Release -j8
   cmake --install . --config Release

5. Add to Python path:
   pip uninstall opencv-python opencv-contrib-python -y
   pip install "C:\\opencv-cuda\\lib\\python3.9\\site-packages"

6. Run diagnose_cuda.py again to verify

ALTERNATIVE - Use Python wheels with CUDA:
===========================================
(Experimental, may work faster)

pip uninstall opencv-python opencv-contrib-python -y
pip install opencv-contrib-python --upgrade --force-reinstall

If that doesn't work, search for opencv-python-headless
or use pre-built wheels from https://github.com/opencv/opencv-python/releases
""")
print("=" * 70)

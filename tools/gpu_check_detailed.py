"""
Detailed GPU and CUDA Diagnostics for RTX 3050
Helps troubleshoot GPU detection issues
"""
import sys
import subprocess
import os

def check_nvidia_driver():
    """Check if NVIDIA driver is installed"""
    print("\n" + "=" * 70)
    print("1. CHECKING NVIDIA DRIVER")
    print("=" * 70)
    
    try:
        output = subprocess.check_output(['nvidia-smi'], stderr=subprocess.STDOUT).decode()
        print("✓ NVIDIA Driver is installed\n")
        # Parse driver info
        lines = output.split('\n')
        for line in lines:
            if 'Driver Version' in line or 'RTX' in line or 'Tesla' in line:
                print(f"  {line.strip()}")
        return True
    except FileNotFoundError:
        print("✗ nvidia-smi not found - NVIDIA Driver may not be installed")
        print("  Download: https://www.nvidia.com/Download/driverDetails.aspx")
        return False
    except Exception as e:
        print(f"✗ Error checking driver: {e}")
        return False

def check_cuda_toolkit():
    """Check if CUDA Toolkit is installed"""
    print("\n" + "=" * 70)
    print("2. CHECKING CUDA TOOLKIT")
    print("=" * 70)
    
    cuda_paths = [
        "C:\\Program Files\\NVIDIA GPU Computing Toolkit\\CUDA\\v11.8",
        "C:\\Program Files\\NVIDIA GPU Computing Toolkit\\CUDA\\v12.0",
        "C:\\Program Files\\NVIDIA GPU Computing Toolkit\\CUDA\\v12.1",
    ]
    
    cuda_found = False
    for path in cuda_paths:
        if os.path.exists(path):
            print(f"✓ CUDA Toolkit found at: {path}")
            cuda_found = True
            break
    
    if not cuda_found:
        print("✗ CUDA Toolkit not found in standard locations")
        print("  Download: https://developer.nvidia.com/cuda-downloads")
    
    return cuda_found

def check_opencv_cuda():
    """Check if OpenCV was built with CUDA support"""
    print("\n" + "=" * 70)
    print("3. CHECKING OPENCV CUDA SUPPORT")
    print("=" * 70)
    
    try:
        import cv2
        
        # Check if CUDA module exists
        if hasattr(cv2, 'cuda'):
            print("✓ OpenCV has CUDA module")
            
            # Check CUDA enabled device count
            try:
                device_count = cv2.cuda.getCudaEnabledDeviceCount()
                print(f"✓ CUDA Devices Found: {device_count}")
                
                if device_count > 0:
                    # List devices
                    for i in range(device_count):
                        try:
                            cv2.cuda.setDevice(i)
                            name = cv2.cuda.getDevice()
                            print(f"  Device {i}: CUDA-capable GPU detected")
                        except Exception as e:
                            print(f"  Device {i}: Error - {e}")
                    
                    return True
                else:
                    print("✗ No CUDA devices detected by OpenCV")
                    return False
                    
            except Exception as e:
                print(f"✗ Error checking CUDA devices: {e}")
                return False
        else:
            print("✗ OpenCV does NOT have CUDA module")
            print("  Need to rebuild OpenCV with CUDA support")
            print("  Run: python tools\\build_opencv_cuda.ps1")
            return False
            
    except ImportError:
        print("✗ OpenCV not installed")
        return False

def check_gpu_via_nvidia_smi():
    """Check GPU info via nvidia-smi"""
    print("\n" + "=" * 70)
    print("4. GPU INFORMATION (nvidia-smi)")
    print("=" * 70)
    
    try:
        output = subprocess.check_output(['nvidia-smi', '--query-gpu=name,memory.total,driver_version', '--format=csv,noheader'], 
                                        stderr=subprocess.STDOUT).decode()
        print("GPU Details:")
        print(output)
        return True
    except:
        print("✗ Could not retrieve GPU info")
        return False

def check_cuda_environment():
    """Check CUDA environment variables"""
    print("\n" + "=" * 70)
    print("5. CUDA ENVIRONMENT VARIABLES")
    print("=" * 70)
    
    env_vars = ['CUDA_PATH', 'CUDA_HOME', 'CUDA_TOOLKIT_ROOT_DIR', 'PATH']
    found_cuda = False
    
    for var in env_vars:
        value = os.environ.get(var)
        if value:
            if 'cuda' in value.lower():
                print(f"✓ {var}: {value}")
                found_cuda = True
            else:
                print(f"  {var}: {value[:80]}...")
    
    if not found_cuda:
        print("✗ No CUDA environment variables found")
        print("  Need to add CUDA to PATH")
    
    return found_cuda

def check_python_environment():
    """Check Python environment info"""
    print("\n" + "=" * 70)
    print("6. PYTHON ENVIRONMENT")
    print("=" * 70)
    
    print(f"Python Version: {sys.version}")
    print(f"Python Executable: {sys.executable}")
    
    try:
        import cv2
        print(f"✓ OpenCV Version: {cv2.__version__}")
        print(f"  OpenCV Path: {cv2.__file__}")
        return True
    except ImportError:
        print("✗ OpenCV not installed")
        return False

def suggest_fixes(driver_ok, cuda_ok, opencv_cuda_ok):
    """Provide suggestions based on what's missing"""
    print("\n" + "=" * 70)
    print("TROUBLESHOOTING STEPS")
    print("=" * 70)
    
    if not driver_ok:
        print("\n1. Install NVIDIA Driver:")
        print("   - Go to: https://www.nvidia.com/Download/driverDetails.aspx")
        print("   - Search for RTX 3050")
        print("   - Download and install latest driver")
        print("   - Restart PC")
    
    if not cuda_ok:
        print("\n2. Install CUDA Toolkit:")
        print("   - Go to: https://developer.nvidia.com/cuda-downloads")
        print("   - Select: Windows 10/11, x86_64, CUDA 12.1")
        print("   - Install to default location")
        print("   - Restart PowerShell after installation")
    
    if driver_ok and cuda_ok and not opencv_cuda_ok:
        print("\n3. Rebuild OpenCV with CUDA Support:")
        print("   cd D:\\robot_control_system\\tools")
        print("   .\\build_opencv_cuda.ps1")
        print("   (This will take 30-60 minutes)")

def main():
    print("\n" + "=" * 70)
    print("NVIDIA RTX 3050 GPU DIAGNOSTICS")
    print("=" * 70)
    
    driver_ok = check_nvidia_driver()
    cuda_ok = check_cuda_toolkit()
    opencv_cuda_ok = check_opencv_cuda()
    
    check_gpu_via_nvidia_smi()
    check_cuda_environment()
    check_python_environment()
    
    suggest_fixes(driver_ok, cuda_ok, opencv_cuda_ok)
    
    # Final summary
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    
    if driver_ok and cuda_ok and opencv_cuda_ok:
        print("✓ All systems OK - GPU should be detected!")
        print("\nTry running: python main_controller.py --server-host localhost --serial-port COM6")
    else:
        print("✗ Issues detected - follow troubleshooting steps above")
        if not opencv_cuda_ok:
            print("\n⚠ MOST LIKELY ISSUE: OpenCV not built with CUDA")
            print("   Run: cd tools && .\\build_opencv_cuda.ps1")

if __name__ == "__main__":
    main()

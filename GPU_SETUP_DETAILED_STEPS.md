# Detailed GPU Setup Steps for RTX 3050

## Overview

Your system has all prerequisites:
- ✅ NVIDIA RTX 3050 (6GB VRAM)
- ✅ NVIDIA Driver 577.00
- ✅ CUDA Toolkit 12.1
- ⏳ **Missing**: cuDNN 8.9.2 (needed for CUDA OpenCV)

This guide will walk you through installing cuDNN and enabling GPU acceleration.

---

## Step 1: Download cuDNN 8.9.2

### 1.1 Go to NVIDIA cuDNN Download Page
- **Link**: https://developer.nvidia.com/cudnn
- **Required**: NVIDIA Developer Account (free, takes 2 minutes to register)

### 1.2 Download cuDNN for CUDA 12.x
1. Click **Download cuDNN**
2. Select version **cuDNN 8.9.2**
3. Choose **cuDNN for CUDA 12.x**
4. Select **Windows x86_64**
5. Download: `cudnn-windows-x86_64-8.9.2.26_cuda12-archive.zip` (~600 MB)

### 1.3 Extract Files

Create extraction directory:
```powershell
# Run as Administrator
mkdir "C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.1\cudnn"
```

Extract the zip file contents to:
```
C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.1\cudnn
```

After extraction, verify these folders exist:
- `C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.1\cudnn\bin` (DLL files)
- `C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.1\cudnn\lib` (library files)
- `C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.1\cudnn\include` (header files)

---

## Step 2: Set Environment Variables

### 2.1 Add cuDNN to System PATH

1. **Open Environment Variables**:
   - Press `Win + R`
   - Type: `sysdm.cpl`
   - Click **Environment Variables**

2. **Add cuDNN to PATH**:
   - Click **Edit** under System variables **PATH**
   - Click **New**
   - Add: `C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.1\cudnn\bin`
   - Click **OK**, then **OK** again

3. **Add cuDNN Library Path** (optional but recommended):
   - In System variables, click **New**
   - Variable name: `CUDNN_PATH`
   - Variable value: `C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.1\cudnn`
   - Click **OK**

### 2.2 Verify Environment Variables
```powershell
# Open new PowerShell window and check
echo $env:Path  # Should contain cuDNN bin path
echo $env:CUDNN_PATH  # Should show cuDNN path
```

---

## Step 3: Prepare Virtual Environment

### 3.1 Activate Your Virtual Environment

```powershell
cd D:\robot_control_system
.\venv\Scripts\Activate.ps1
```

You should see `(venv)` at the start of your prompt.

### 3.2 Verify Current Python Environment

```powershell
python --version  # Should be 3.9.x
pip list | findstr opencv  # Check current OpenCV
```

Expected output: `opencv-python 4.8.1.78`

---

## Step 4: Install CUDA-enabled OpenCV

### 4.1 Remove Current OpenCV

```powershell
pip uninstall opencv-python -y
pip uninstall opencv-python-headless -y
pip uninstall opencv-contrib-python -y
```

### 4.2 Install cuDNN Python Package (Important!)

```powershell
# This is required for the CUDA wheel to work
pip install cudnn
```

Expected output:
```
Successfully installed cudnn-9.x.x
```

### 4.3 Install CUDA OpenCV Wheel

**Option A: Install from GitHub (Recommended)**

```powershell
# This is the pre-built wheel with CUDA 12.1 support
pip install https://github.com/cudawarped/opencv-python-cuda-wheels/releases/download/4.8.0.74/opencv_contrib_python-4.8.0+c4a576a-cp36-abi3-win_amd64.whl
```

Expected output:
```
Successfully installed opencv-contrib-python-4.8.0+c4a576a
```

**Option B: Download First (If Option A fails)**

1. Go to: https://github.com/cudawarped/opencv-python-cuda-wheels/releases/tag/4.8.0.74
2. Download: `opencv_contrib_python-4.8.0+c4a576a-cp36-abi3-win_amd64.whl`
3. Save to: `D:\robot_control_system\`
4. Install:
```powershell
cd D:\robot_control_system
pip install .\opencv_contrib_python-4.8.0+c4a576a-cp36-abi3-win_amd64.whl
```

### 4.4 Verify NumPy Compatibility

The CUDA wheel requires numpy <2, verify it's correct:

```powershell
pip list | findstr numpy
# Should show: numpy 1.26.4 or similar 1.x version
```

If numpy is 2.x, downgrade:
```powershell
pip install "numpy<2"
```

---

## Step 5: Verify GPU Detection

### 5.1 Quick Test

```powershell
python -c "import cv2; print(f'OpenCV {cv2.__version__}'); devices = cv2.cuda.getCudaEnabledDeviceCount(); print(f'CUDA Devices: {devices}')"
```

**Expected output:**
```
OpenCV 4.8.0
CUDA Devices: 1
```

If you see `CUDA Devices: 0`, the DLLs are still not found - check Step 2.

### 5.2 Detailed Diagnostics

```powershell
cd D:\robot_control_system
python tools/gpu_check_detailed.py
```

**Expected output should show:**
```
✓ CUDA Devices Found: 1
✓ OpenCV CUDA: Available
```

### 5.3 Test CUDA Functionality

```powershell
python << 'EOF'
import cv2
import numpy as np

# Check basic CUDA functionality
print(f"OpenCV version: {cv2.__version__}")
print(f"CUDA Devices: {cv2.cuda.getCudaEnabledDeviceCount()}")
print(f"Device Name: {cv2.cuda.printCudaDeviceInfo(0)}")

# Test GPU memory
gpu_mat = cv2.cuda_GpuMat(100, 100, cv2.CV_32F)
print(f"GPU Mat created: {gpu_mat.size()}")

print("\n✓ GPU is working correctly!")
EOF
```

**Expected output:**
```
OpenCV version: 4.8.0
CUDA Devices: 1
Device Name: NVIDIA GeForce RTX 3050
GPU Mat created: (100, 100)

✓ GPU is working correctly!
```

---

## Step 6: Update Code for GPU (Optional)

If GPU is detected, the code will automatically use it. But you can verify in logs:

### 6.1 Check Robot System GPU Status

```powershell
cd D:\robot_control_system\client
python main_controller.py --server-host localhost --serial-port COM6
```

**Expected output:**
```
======================================================================
GPU INFORMATION
======================================================================
✓ NVIDIA GPU: RTX 3050 - 2560 CUDA Cores
✓ OpenCV CUDA: Available
✓ Running in GPU mode (fast) - FP16 Inference
======================================================================
```

### 6.2 Performance Metrics

Watch the FPS output:
- **CPU Mode**: 3-8 FPS (current)
- **GPU Mode**: 20-30 FPS (with RTX 3050 FP16)

---

## Step 7: Troubleshooting

### Issue: "DLL load failed"

**Cause**: cuDNN DLLs not in PATH

**Solution**:
```powershell
# Verify cuDNN path
dir "C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.1\cudnn\bin\*.dll"

# Should show many DLL files including:
# cudnn64_8.dll
# cudnn_ops64_8.dll
# cublasLt64_12.dll
```

If not found, re-extract cuDNN to correct location.

### Issue: "CUDA Devices: 0" after installation

**Cause 1**: cuDNN not installed
```powershell
pip install cudnn
```

**Cause 2**: PATH not updated
```powershell
# Restart PowerShell window to reload environment
# Then verify
echo $env:Path | findstr cudnn
```

**Cause 3**: Wrong wheel version
```powershell
# Verify wheel version
pip show opencv-contrib-python
# Should show: Version: 4.8.0+c4a576a
```

### Issue: "Module not found: cudnn"

```powershell
# Make sure you installed the cudnn package
pip install cudnn --upgrade
```

### Issue: OpenCV still using CPU

**Solution**: Check which OpenCV is loaded
```powershell
python -c "import cv2; print(cv2.__file__)"

# Should be in venv:
# D:\robot_control_system\venv\lib\site-packages\cv2
```

If it's in system Python path, you have a PATH ordering issue.

---

## Step 8: Verification Checklist

Before running the robot system, verify all these:

- [ ] cuDNN 8.9.2 extracted to `C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.1\cudnn`
- [ ] cuDNN\bin added to System PATH (restart PowerShell after!)
- [ ] Virtual environment activated: `(venv)` visible in prompt
- [ ] OpenCV version 4.8.0: `pip list | findstr opencv`
- [ ] cuDNN Python package installed: `pip list | findstr cudnn`
- [ ] NumPy <2: `pip list | findstr numpy` (should be 1.26.4)
- [ ] GPU detection works: `python -c "import cv2; print(cv2.cuda.getCudaEnabledDeviceCount())"`
- [ ] GPU diagnostics pass: `python tools/gpu_check_detailed.py`

---

## Step 9: Run Robot System with GPU

Once everything is verified:

### 9.1 Start the Robot Client

```powershell
cd D:\robot_control_system\client
python main_controller.py --server-host localhost --serial-port COM6
```

### 9.2 Expected GPU Output

```
======================================================================
GPU INFORMATION
======================================================================
✓ NVIDIA GPU: RTX 3050 - 2560 CUDA Cores
✓ OpenCV CUDA: Available
✓ FP16 Inference: Enabled (2x speed, 50% memory)
======================================================================

✓ System running at 20-30 FPS with GPU acceleration
```

### 9.3 Monitor GPU Usage

In another PowerShell window:

```powershell
# Real-time GPU monitoring
while ($true) {
    nvidia-smi
    Start-Sleep -Seconds 2
}
```

You should see GPU memory increasing and GPU-Util showing usage.

---

## Performance Comparison

| Setting | FPS | Memory | Note |
|---------|-----|--------|------|
| **CPU Mode (Current)** | 3-8 | Low | Fully functional |
| **GPU Mode (Goal)** | 20-30 | 2-4GB | With RTX 3050 FP16 |
| **GPU FP32** | 15-20 | 4-6GB | Higher precision |

---

## Summary of All Commands

Quick reference - run these in order:

```powershell
# 1. Extract cuDNN (manual step - see Step 1)

# 2. Activate venv
cd D:\robot_control_system
.\venv\Scripts\Activate.ps1

# 3. Install cuDNN Python package
pip install cudnn

# 4. Remove old OpenCV
pip uninstall opencv-python opencv-python-headless opencv-contrib-python -y

# 5. Install CUDA OpenCV
pip install https://github.com/cudawarped/opencv-python-cuda-wheels/releases/download/4.8.0.74/opencv_contrib_python-4.8.0+c4a576a-cp36-abi3-win_amd64.whl

# 6. Ensure numpy <2
pip install "numpy<2"

# 7. Test GPU
python -c "import cv2; print(f'CUDA Devices: {cv2.cuda.getCudaEnabledDeviceCount()}')"

# 8. Run diagnostics
python tools/gpu_check_detailed.py

# 9. Run robot system
cd client
python main_controller.py --server-host localhost --serial-port COM6
```

---

## Alternative: If CUDA Setup Fails

If you encounter persistent issues, stay on CPU mode - the system works perfectly:

```powershell
# Just use standard OpenCV (already installed)
pip install opencv-python==4.8.1.78
```

The system will run at 3-8 FPS which is still fully functional. GPU setup can be attempted later.

---

## Need Help?

If you get stuck at any step:

1. **cuDNN extraction issues?** → Ensure running as Administrator
2. **PATH not updating?** → Close all PowerShell windows and open new one
3. **Still seeing CUDA Devices: 0?** → Run diagnostics: `python tools/gpu_check_detailed.py`
4. **DLL errors?** → Verify cuDNN extracted correctly and DLL files exist

Good luck! Once complete, you'll get 3-4x speed improvement! 🚀

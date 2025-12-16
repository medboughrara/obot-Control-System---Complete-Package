# RTX 3050 GPU Optimization

## Updated Configuration

The robot control system has been optimized for **NVIDIA RTX 3050** GPU.

### RTX 3050 Specifications
- **Architecture**: Ampere (Compute Capability 8.6)
- **CUDA Cores**: 2560
- **Memory**: 2GB/4GB VRAM
- **Memory Bandwidth**: 192 GB/s
- **Max Power**: 70W

## Optimizations Applied

### 1. **GPU Acceleration**
- Backend: `DNN_BACKEND_CUDA` (native NVIDIA CUDA)
- Target: `DNN_TARGET_CUDA_FP16` (16-bit floating point)
- This uses Tensor Cores for faster inference with reduced memory footprint

### 2. **FP16 Precision**
- Reduces memory usage by 50% compared to FP32
- Maintains accuracy while improving speed
- Ideal for RTX 3050's 2GB base VRAM

### 3. **Performance Expectations**

| Model | Mode | Expected FPS | Latency |
|-------|------|-------------|---------|
| YOLOv3-tiny | FP16 | 40-50 FPS | 20-25ms |
| YOLOv3 | FP16 | 20-30 FPS | 33-50ms |
| YOLOv3 | FP32 (fallback) | 12-18 FPS | 55-85ms |

### 4. **Memory Optimization**
- FP16 inference: ~1.5GB VRAM
- FP32 inference: ~3GB VRAM
- Batch size: 1 (optimized for real-time inference)

## Running with RTX 3050

### Check GPU Detection
```powershell
cd D:\robot_control_system
python -c "import cv2; print(cv2.cuda.getCudaEnabledDeviceCount(), 'CUDA devices')"
```

### Run Robot Client
```powershell
cd client
python main_controller.py --server-host localhost --serial-port COM6
```

### Expected Output
```
Configuring RTX 3050 GPU for inference...
Found 1 CUDA-capable GPU(s)
  GPU 0: Compute Capability 8.6 (RTX 3050 - 2560 CUDA Cores)
Setting up RTX 3050 backend on GPU 0...
✓ RTX 3050 GPU configured (CUDA FP16 - optimized for Ampere architecture)
  - FP16 inference reduces memory bandwidth and improves performance
  - Expected: 20-30 FPS on YOLOv3, 40-50 FPS on YOLOv3-tiny
```

## Fallback Strategy

If GPU initialization fails:
1. **CUDA FP32**: Standard CUDA without FP16 (slightly slower)
2. **CPU Mode**: Full CPU inference (significantly slower)

Auto-fallback is handled transparently - system will still work on CPU if needed.

## Model Recommendations

For RTX 3050:

### ✅ **Recommended**
- **YOLOv3-tiny**: Best balance of speed (40-50 FPS) and accuracy
- **YOLOv3**: Good accuracy with acceptable speed (20-30 FPS)

### ⚠️ **Not Recommended**
- YOLOv4: Too heavy, will run slow on RTX 3050
- YOLOv5: Better to use if available, lighter architecture

## Performance Tuning

### To increase FPS:
```python
# Use YOLOv3-tiny instead of YOLOv3
# Reduce input resolution from 416x416 to 320x320 (in detect_objects method)
blob = cv2.dnn.blobFromImage(frame, 1/255.0, (320, 320), swapRB=True, crop=False)
```

### To increase accuracy:
```python
# Use YOLOv3 (slightly slower but more accurate)
# Keep input at 416x416 for better detection
```

## CUDA Installation (if not detected)

```powershell
cd tools
python diagnose_cuda.py
```

If CUDA not detected:
1. Install NVIDIA CUDA Toolkit 11.8+
2. Build OpenCV with CUDA support:
   ```powershell
   .\build_opencv_cuda.ps1
   ```

## Power Consumption

RTX 3050 is very power-efficient:
- Idle: ~5W
- FP16 Inference: 40-50W
- Max Load: 70W

Suitable for:
- Laptop integration (many laptops with RTX 3050)
- Edge computing
- Real-time robotics applications

---

**Updated**: December 15, 2025

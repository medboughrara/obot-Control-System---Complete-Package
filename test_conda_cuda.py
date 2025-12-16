import cv2
print(f'OpenCV {cv2.__version__}')
print(f'Has CUDA: {hasattr(cv2, "cuda")}')
try:
    devices = cv2.cuda.getCudaEnabledDeviceCount()
    print(f'CUDA Devices: {devices}')
except Exception as e:
    print(f'CUDA error: {e}')
    
# Check build info
info = cv2.getBuildInformation()
if 'CUDA' in info:
    print('✓ Built with CUDA support')
else:
    print('⚠ Built without CUDA')

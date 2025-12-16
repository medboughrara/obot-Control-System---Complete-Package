@echo off
REM Robot Control System - Conda GPU Environment Launcher
REM This script runs the robot system in the Conda environment with CUDA support

echo ============================================================
echo  ROBOT CONTROL SYSTEM - CONDA GPU ENVIRONMENT
echo ============================================================
echo.
echo Environment: robot-gpu
echo Python: 3.9
echo OpenCV: 4.11.0 (conda-forge)
echo CUDA Toolkit: 11.8.0
echo NumPy: 1.26.4
echo.

REM Run the robot controller
C:\Users\Lenovo\miniconda3\Scripts\conda.exe run -n robot-gpu python D:\robot_control_system\client\main_controller.py --server-host localhost --serial-port COM6

pause

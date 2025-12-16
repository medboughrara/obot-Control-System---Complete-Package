@echo off
REM Copy all robot control files to organized structure

echo Copying robot control system files...

REM Copy client files
copy "d:\poject RAIA\main_controller.py" "d:\robot_control_system\client\" >nul 2>&1
copy "d:\poject RAIA\object_avoid_robot.py" "d:\robot_control_system\client\" >nul 2>&1
copy "d:\poject RAIA\diagnose_cuda.py" "d:\robot_control_system\tools\" >nul 2>&1

REM Copy server files
copy "d:\poject RAIA\robot_server.py" "d:\robot_control_system\server\" >nul 2>&1

REM Copy scripts
copy "d:\poject RAIA\build_opencv_cuda.ps1" "d:\robot_control_system\tools\" >nul 2>&1

REM Copy documentation  
copy "d:\poject RAIA\TCP_SYSTEM_README.md" "d:\robot_control_system\" >nul 2>&1

echo.
echo Files organized successfully!
echo.
echo Structure:
echo   robot_control_system/
echo     ├── client/
echo     │   ├── main_controller.py
echo     │   ├── tcp_client.py
echo     │   ├── robot_controller.py
echo     │   └── object_avoid_robot.py
echo     ├── server/
echo     │   └── robot_server.py
echo     ├── tools/
echo     │   ├── diagnose_cuda.py
echo     │   └── build_opencv_cuda.ps1
echo     ├── TCP_SYSTEM_README.md
echo     └── requirements.txt
echo.
pause

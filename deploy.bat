@echo off
REM ESP32-C3 RC Car 代码部署脚本 (Windows)
REM 使用方法: deploy.bat [COM端口]
REM 示例: deploy.bat COM3

setlocal

REM 默认COM端口（请根据实际情况修改）
set DEFAULT_PORT=COM3

REM 获取串口参数，如果没有提供则使用默认值
if "%1"=="" (
    set PORT=%DEFAULT_PORT%
) else (
    set PORT=%1
)

echo ==========================================
echo ESP32-C3 RC Car 代码部署工具
echo ==========================================
echo 串口: %PORT%
echo.

REM 检查工具
where mpremote >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    set TOOL=mpremote
    echo 使用 mpremote 工具
    goto :upload
)

python -m mpremote --help >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    set TOOL=python_mpremote
    echo 使用 python -m mpremote 工具
    goto :upload
)

where ampy >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    set TOOL=ampy
    echo 使用 ampy 工具
    goto :upload
)

python -m ampy --help >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    set TOOL=python_ampy
    echo 使用 python -m ampy 工具
    goto :upload
)

echo 错误: 未找到部署工具
echo.
echo 请安装以下工具之一:
echo   pip install mpremote  # 推荐
echo   或
echo   pip install adafruit-ampy
pause
exit /b 1

:upload
echo.
echo 正在上传文件...
echo.

REM 上传文件
if "%TOOL%"=="mpremote" (
    mpremote connect %PORT% cp main.py :
    if errorlevel 1 goto :error
    mpremote connect %PORT% cp motor_controller.py :
    if errorlevel 1 goto :error
    mpremote connect %PORT% cp servo_controller.py :
    if errorlevel 1 goto :error
) else if "%TOOL%"=="python_mpremote" (
    python -m mpremote connect %PORT% cp main.py :
    if errorlevel 1 goto :error
    python -m mpremote connect %PORT% cp motor_controller.py :
    if errorlevel 1 goto :error
    python -m mpremote connect %PORT% cp servo_controller.py :
    if errorlevel 1 goto :error
) else if "%TOOL%"=="ampy" (
    ampy --port %PORT% put main.py
    if errorlevel 1 goto :error
    ampy --port %PORT% put motor_controller.py
    if errorlevel 1 goto :error
    ampy --port %PORT% put servo_controller.py
    if errorlevel 1 goto :error
) else if "%TOOL%"=="python_ampy" (
    python -m ampy --port %PORT% put main.py
    if errorlevel 1 goto :error
    python -m ampy --port %PORT% put motor_controller.py
    if errorlevel 1 goto :error
    python -m ampy --port %PORT% put servo_controller.py
    if errorlevel 1 goto :error
)

echo.
echo ==========================================
echo 所有文件上传完成！
echo ==========================================
echo.
echo 下一步:
echo 1. 使用串口工具连接查看输出
echo 2. 或运行: mpremote connect %PORT% run main.py
echo.
pause
exit /b 0

:error
echo.
echo 上传失败！请检查:
echo 1. 串口是否正确: %PORT%
echo 2. ESP32-C3 是否已连接
echo 3. 是否已刷入 MicroPython 固件
echo 4. 是否有其他程序占用串口
echo.
pause
exit /b 1


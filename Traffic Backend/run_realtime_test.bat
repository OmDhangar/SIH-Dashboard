@echo off
echo ========================================
echo Real-Time Traffic Simulator Test Suite
echo ========================================
echo.
echo Choose a test to run:
echo.
echo 1. Complete Frontend Integration Test (Recommended)
echo 2. Basic Real-Time Data Simulator
echo 3. Frontend Data Simulator Only
echo 4. Original Test (test_realtime_data.py)
echo.
set /p choice="Enter your choice (1-4): "

if "%choice%"=="1" (
    echo.
    echo Starting Complete Frontend Integration Test...
    echo This will test both data ingestion and frontend endpoints
    echo.
    python test_frontend_realtime.py
) else if "%choice%"=="2" (
    echo.
    echo Starting Real-Time Traffic Simulator...
    echo This sends data to backend ingestion endpoints
    echo.
    python realtime_traffic_simulator.py
) else if "%choice%"=="3" (
    echo.
    echo Starting Frontend Data Simulator...
    echo This provides data directly for frontend testing
    echo.
    python frontend_data_simulator.py
) else if "%choice%"=="4" (
    echo.
    echo Starting Original Test...
    echo.
    python test_realtime_data.py
) else (
    echo Invalid choice. Please run the script again.
    pause
    exit /b
)

echo.
echo Test completed. Press any key to exit.
pause

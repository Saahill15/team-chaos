@echo off
REM TESS - Quick Network Setup for Person 4 & 5 Integration
REM This script helps setup network access between PCs

echo.
echo ╔══════════════════════════════════════════════════════╗
echo ║  TESS - Network Setup Helper                         ║
echo ║  Person 4 (Frontend) ↔ Person 5 (Analytics Backend) ║
echo ╚══════════════════════════════════════════════════════╝
echo.

REM Get current IP address
echo 🔍 Detecting network configuration...
echo.
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /c:"IPv4 Address"') do (
    set IP=%%a
    set IP=!IP: =!
)

echo ✅ Server IP Address: %IP%
echo.
echo ════════════════════════════════════════════════════════
echo.
echo 📋 Choose Setup Mode:
echo.
echo [1] Start Backend Server (Person 5)
echo     - Analytics engine and API
echo     - Will be accessible from network
echo.
echo [2] Access from Another PC (Person 4)
echo     - Get connection URL
echo     - Setup instructions
echo.
echo [3] Configure Firewall
echo     - Allow port 5000
echo.
echo [4] Test Network Connection
echo     - Verify server is accessible
echo.
echo [5] Exit
echo.
echo ════════════════════════════════════════════════════════
echo.

set /p choice="Enter your choice (1-5): "

if "%choice%"=="1" goto start_server
if "%choice%"=="2" goto client_info
if "%choice%"=="3" goto firewall
if "%choice%"=="4" goto test_connection
if "%choice%"=="5" goto end

:start_server
echo.
echo 🚀 Starting TESS Backend Server...
echo.
echo Server will be accessible at:
echo    Local:   http://localhost:5000
echo    Network: http://%IP%:5000
echo.
echo ⚠️  Make sure Windows Firewall allows port 5000
echo.
cd backend
python src/main.py
goto end

:client_info
echo.
echo 📡 Network Access Information
echo ════════════════════════════════════════════════════════
echo.
echo From Another PC (Same WiFi Network):
echo.
echo 🏠 Main Dashboard:
echo    http://%IP%:5000/
echo.
echo 📊 Analytics Dashboard:
echo    http://%IP%:5000/analytics
echo.
echo 🔌 API Endpoint:
echo    http://%IP%:5000/api
echo.
echo ════════════════════════════════════════════════════════
echo.
echo 📝 Setup Instructions:
echo.
echo 1. Make sure backend server is running on this PC
echo 2. Open browser on another PC (same network)
echo 3. Go to: http://%IP%:5000/
echo 4. Both dashboards will work automatically!
echo.
echo 💡 For separate frontend development:
echo    - Copy 'frontend' folder to other PC
echo    - Open frontend/js/config.js
echo    - Change MODE to 'network'
echo    - Update SERVER_IP to '%IP%'
echo.
pause
goto end

:firewall
echo.
echo 🔥 Configuring Windows Firewall...
echo.
echo Creating rule for port 5000...
netsh advfirewall firewall add rule name="TESS Flask Server" dir=in action=allow protocol=TCP localport=5000
echo.
if %errorlevel%==0 (
    echo ✅ Firewall rule added successfully!
) else (
    echo ⚠️  Failed to add firewall rule
    echo    Please run this script as Administrator
)
echo.
pause
goto end

:test_connection
echo.
echo 🧪 Testing Network Connection...
echo.
echo Testing local connection...
curl -s http://localhost:5000/api -UseBasicParsing 2>nul
if %errorlevel%==0 (
    echo ✅ Local connection working!
) else (
    echo ⚠️  Server not running locally
)
echo.
echo Testing network connection...
curl -s http://%IP%:5000/api -UseBasicParsing 2>nul
if %errorlevel%==0 (
    echo ✅ Network connection working!
    echo    Accessible at: http://%IP%:5000
) else (
    echo ⚠️  Network connection failed
    echo    - Check if server is running
    echo    - Check firewall settings
)
echo.
pause
goto end

:end
echo.
echo Thank you for using TESS!

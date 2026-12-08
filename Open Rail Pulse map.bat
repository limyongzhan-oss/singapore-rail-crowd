@echo off
rem Double-click to open the Singapore Rail Pulse map.
cd /d "%~dp0"
rem The random number after ? stops the browser showing an old saved copy of the map.
netstat -ano | findstr /r /c:":8000 .*LISTENING" >nul && (start "" "http://localhost:8000/?%RANDOM%" & exit /b)
echo Map is running at http://localhost:8000/
echo Keep this window open while using it. Close it to stop.
start "" /b cmd /c "ping -n 3 127.0.0.1 >nul & start http://localhost:8000/?%RANDOM%"
".venv\Scripts\python.exe" -m http.server 8000 --bind 127.0.0.1 -d docs
pause

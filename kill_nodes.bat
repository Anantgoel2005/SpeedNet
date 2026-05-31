@echo off
echo 🛑 Stopping all SpeedNet Simulation processes...

:: /F = Forcefully terminate
:: /IM = Image Name (the program name)
taskkill /F /IM python.exe

echo 💀 All Python processes killed.
pause
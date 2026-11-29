@echo off
rem Ferma il bot avviato senza finestra.
for /f "tokens=5" %%p in ('netstat -ano ^| findstr "127.0.0.1:47777.*LISTENING"') do taskkill /pid %%p /f 2>nul
echo Bot fermato.
pause

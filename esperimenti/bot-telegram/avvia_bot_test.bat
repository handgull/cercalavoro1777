@echo off
rem Avvio con finestra visibile, per i test: si vedono i messaggi del bot.
cd /d "%~dp0"
py -3 bot.py 2>nul || python bot.py
pause

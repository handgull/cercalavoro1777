@echo off
rem Avvio senza finestra (per l avvio automatico con Windows).
cd /d "%~dp0"
where pyw >nul 2>nul && (start "" pyw -3 bot.py) || (start "" pythonw bot.py)

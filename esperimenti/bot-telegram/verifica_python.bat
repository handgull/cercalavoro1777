@echo off
echo Verifica Python per il bot flutterWork
echo.
py -3 --version 2>nul || echo [py] launcher non trovato
python --version 2>nul || echo [python] non trovato
where python 2>nul
echo.
echo Serve Python 3.8 o superiore. Se vedi una versione 3.8+ va bene.
pause

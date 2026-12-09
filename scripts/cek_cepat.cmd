@echo off
setlocal
cd /d "%~dp0.."
python scripts\finalisasi_m4.py %*
exit /b %errorlevel%

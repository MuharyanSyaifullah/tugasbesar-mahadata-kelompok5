@echo off
setlocal
cd /d "%~dp0.."
python scripts\get_data.py || exit /b 1
python src\eda_lengkap.py || exit /b 1
python src\train_als_lanjutan.py || exit /b 1
if "%RUN_MULTIUSER%"=="1" python src\export_multiuser.py || exit /b 1
echo Pipeline selesai. Periksa folder results\

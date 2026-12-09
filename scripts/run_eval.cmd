@echo off
setlocal
cd /d "%~dp0.."
python tools\verifikasi_proyek.py || exit /b 1
python -m unittest discover -s tests -v || exit /b 1
if "%RUN_PRECISION%"=="1" python src\precision_at_10.py || exit /b 1
if "%RUN_BENCHMARK%"=="1" python src\benchmark_partisi.py || exit /b 1
if "%RUN_TUNING%"=="1" python src\tuning_als.py || exit /b 1
echo Evaluasi ringan selesai.

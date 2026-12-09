@echo off
setlocal
cd /d "%~dp0.."
echo ==================================================
echo FlickSense M4 - Uji dan eksperimen akhir
 echo Mode: eksperiment penuh termasuk data MovieLens 25M
 echo Backup hasil lama dibuat sebelum perhitungan ulang.
 echo Jika ada skrip gagal, proses dihentikan.
 echo ==================================================
python scripts\finalisasi_m4.py --all %*
exit /b %errorlevel%

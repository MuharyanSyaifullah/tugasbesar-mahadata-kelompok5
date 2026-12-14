@echo off
setlocal
cd /d "%~dp0.."

set "PHP_BIN="
set "PHP_ARGS="

where php >nul 2>&1
if %errorlevel%==0 (
    set "PHP_BIN=php"
) else if exist "C:\php-8.5.12-Win32-vs17-x64\php.exe" (
    set "PHP_BIN=C:\php-8.5.12-Win32-vs17-x64\php.exe"
    set "PHP_ARGS=-d extension_dir=C:\php-8.5.12-Win32-vs17-x64\ext -d extension=pdo_pgsql"
) else if exist "C:\xampp\php\php.exe" (
    set "PHP_BIN=C:\xampp\php\php.exe"
    set "PHP_ARGS=-d extension=pdo_pgsql"
) else (
    echo ERROR: PHP CLI tidak ditemukan di PATH maupun folder standar.
    exit /b 1
)

echo Memakai PHP: %PHP_BIN%
echo Buka http://127.0.0.1:8000/
"%PHP_BIN%" %PHP_ARGS% -S 127.0.0.1:8000 -t web


@echo off
cd /d "%~dp0.."
echo Membutuhkan PHP CLI (dengan pdo_pgsql jika memakai PostgreSQL).
echo Buka http://127.0.0.1:8000/
php -S 127.0.0.1:8000 -t web

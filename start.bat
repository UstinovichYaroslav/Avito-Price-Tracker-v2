@echo off
echo Запуск Avito Monitor...
echo.

echo 1. Запуск Django сервера...
start "Django Server" cmd /k "python manage.py runserver"

timeout /t 3 /nobreak >nul

echo 2. Запуск Celery Worker...
start "Celery Worker" cmd /k "celery -A avito_monitor worker -l info"

timeout /t 3 /nobreak >nul

echo 3. Запуск Celery Beat...
start "Celery Beat" cmd /k "celery -A avito_monitor beat -l info"

echo.
echo Все сервисы запущены!
echo Django: http://127.0.0.1:8000
echo Admin: http://127.0.0.1:8000/admin
echo.
echo Нажмите любую клавишу для выхода...
pause >nul

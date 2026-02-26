#!/bin/bash

echo "Запуск Avito Monitor..."
echo ""

echo "1. Запуск Django сервера..."
gnome-terminal -- bash -c "python manage.py runserver; exec bash"

sleep 3

echo "2. Запуск Celery Worker..."
gnome-terminal -- bash -c "celery -A avito_monitor worker -l info; exec bash"

sleep 3

echo "3. Запуск Celery Beat..."
gnome-terminal -- bash -c "celery -A avito_monitor beat -l info; exec bash"

echo ""
echo "Все сервисы запущены!"
echo "Django: http://127.0.0.1:8000"
echo "Admin: http://127.0.0.1:8000/admin"
echo ""
echo "Нажмите Ctrl+C для остановки..."

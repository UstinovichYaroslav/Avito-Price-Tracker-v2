# 🚀 Avito Monitor - Docker Запуск

Полное руководство по запуску проекта с Redis в Docker для Windows и macOS.

## 📋 Содержание
- [Требования](#требования)
- [Установка Docker](#установка-docker)
- [Запуск Redis в Docker](#запуск-redis-в-docker)
- [Настройка проекта](#настройка-проекта)
- [Запуск приложения](#запуск-приложения)
- [Проверка работы](#проверка-работы)
- [Troubleshooting](#troubleshooting)

---

## 📋 Требования

### Общие требования:
- Python 3.11+
- Git
- Docker Desktop (Windows/macOS)
- 4GB+ RAM
- 2GB+ свободного места на диске

### Для Windows:
- Windows 10/11 Pro/Enterprise/Education
- WSL 2 (Windows Subsystem for Linux)
- Docker Desktop for Windows

### Для macOS:
- macOS 10.15+ (Catalina и новее)
- Docker Desktop for Mac

---

## 🔧 Установка Docker

### Windows:
1. **Скачайте Docker Desktop:**
   ```
   https://www.docker.com/products/docker-desktop/
   ```

2. **Включите WSL 2:**
   ```powershell
   # Запуск от имени Администратора
   wsl --install
   ```

3. **Установите Docker Desktop**
   - Запустите установщик
   - Перезагрузите компьютер
   - Запустите Docker Desktop

4. **Проверьте установку:**
   ```powershell
   docker --version
   docker-compose --version
   ```

### macOS:
1. **Установите Homebrew (если нет):**
   ```bash
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   ```

2. **Установите Docker Desktop:**
   ```bash
   brew install --cask docker
   ```

3. **Запустите Docker Desktop**
   - Откройте Applications
   - Запустите Docker Desktop
   - Дождитесь запуска

4. **Проверьте установку:**
   ```bash
   docker --version
   docker-compose --version
   ```

---

## 🐳 Запуск Redis в Docker

### Способ 1: Docker Compose (Рекомендуется)

1. **Создайте файл `docker-compose.yml`:**
   ```yaml
   version: '3.8'
   
   services:
     redis:
       image: redis:7-alpine
       container_name: avito_redis
       restart: unless-stopped
       ports:
         - "6379:6379"
       volumes:
         - redis_data:/data
       command: redis-server --appendonly yes
       networks:
         - avito_network
   
   volumes:
     redis_data:
   
   networks:
     avito_network:
       driver: bridge
   ```

2. **Запустите Redis:**
   ```bash
   # Linux/macOS
   docker-compose up -d
   
   # Windows PowerShell
   docker-compose up -d
   ```

3. **Проверьте статус:**
   ```bash
   docker-compose ps
   ```

### Способ 2: Docker Run

1. **Запустите Redis контейнер:**
   ```bash
   docker run -d \
     --name avito_redis \
     --restart unless-stopped \
     -p 6379:6379 \
     -v redis_data:/data \
     redis:7-alpine \
     redis-server --appendonly yes
   ```

2. **Проверьте работу:**
   ```bash
   docker ps
   ```

---

## ⚙️ Настройка проекта

### 1. Клонируйте репозиторий:
```bash
git clone <URL-репозитория>
cd parser2
```

### 2. Создайте виртуальное окружение:

**Windows (PowerShell):**
```powershell
python -m venv env
.\env\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv env
source env/bin/activate
```

### 3. Установите зависимости:
```bash
pip install -r requirements.txt
```

### 4. Проверьте настройки Redis:

Убедитесь, что в `avito_monitor/settings.py`:
```python
CELERY_BROKER_URL = 'redis://localhost:6379/0'
CELERY_RESULT_BACKEND = 'redis://localhost:6379/0'
```

---

## 🚀 Запуск приложения

### Шаг 1: Подготовка

1. **Убедитесь, что Redis запущен:**
   ```bash
   docker-compose ps
   # Должен показать статус "Up"
   ```

2. **Проверьте подключение к Redis:**
   ```bash
   # Windows
   netstat -an | findstr :6379
   
   # macOS/Linux
   netstat -an | grep :6379
   ```

### Шаг 2: Запуск компонентов

Откройте **3 отдельных терминала**:

#### Терминал 1 - Django сервер:
```bash
cd C:\Users\asrock2\Desktop\code\parser2
.\env\Scripts\activate
python manage.py runserver
```

#### Терминал 2 - Celery Worker:
```bash
cd C:\Users\asrock2\Desktop\code\parser2
.\env\Scripts\activate
celery -A avito_monitor worker --loglevel=info -P solo
```

#### Терминал 3 - Celery Beat:
```bash
cd C:\Users\asrock2\Desktop\code\parser2
.\env\Scripts\activate
celery -A avito_monitor beat --loglevel=info
```

### macOS команды:

#### Терминал 1 - Django сервер:
```bash
cd /path/to/parser2
source env/bin/activate
python manage.py runserver
```

#### Терминал 2 - Celery Worker:
```bash
cd /path/to/parser2
source env/bin/activate
celery -A avito_monitor worker --loglevel=info -P solo
```

#### Терминал 3 - Celery Beat:
```bash
cd /path/to/parser2
source env/bin/activate
celery -A avito_monitor beat --loglevel=info
```

---

## ✅ Проверка работы

### 1. Проверьте Redis:
```bash
# В контейнере Redis
docker exec -it avito_redis redis-cli ping
# Ответ: PONG
```

### 2. Проверьте веб-интерфейс:
- Откройте: http://127.0.0.1:8000/
- Зарегистрируйтесь/войдите

### 3. Проверьте Worker:
В терминале Worker должно быть:
```
[INFO] Connected to redis://localhost:6379/0
[INFO] celery@hostname ready.
```

### 4. Проверьте Beat:
В терминале Beat должно быть:
```
[INFO] beat: Starting...
[INFO] Scheduler: Sending due task check-all-searches
```

### 5. Тестовая проверка:
- Создайте поисковый запрос
- Нажмите кнопку "Проверить"
- Проверьте логи Worker

---

## 🔧 Управление Docker

### Остановка Redis:
```bash
docker-compose down
```

### Запуск Redis:
```bash
docker-compose up -d
```

### Просмотр логов:
```bash
docker-compose logs redis
```

### Перезапуск Redis:
```bash
docker-compose restart redis
```

### Удаление данных Redis:
```bash
docker-compose down -v
```

---

## 🚨 Troubleshooting

### Проблема: Redis не запускается
**Решение:**
```bash
# Проверьте статус Docker Desktop
docker --version

# Перезапустите Docker Desktop
docker-compose down
docker-compose up -d
```

### Проблема: Port 6379 уже занят
**Решение:**
```bash
# Найдите процесс
netstat -ano | findstr :6379

# Убейте процесс (Windows)
taskkill /PID <номер_процесса> /F

# Убейте процесс (macOS/Linux)
kill -9 <номер_процесса>
```

### Проблема: Worker не подключается к Redis
**Решение:**
```bash
# Проверьте, что Redis запущен
docker-compose ps

# Проверьте порт
netstat -an | findstr :6379

# Проверьте настройки в settings.py
CELERY_BROKER_URL = 'redis://localhost:6379/0'
```

### Проблема: Celery ошибки в Windows
**Решение:**
```bash
# Используйте solo пул
celery -A avito_monitor worker --loglevel=info -P solo

# Или установите переменную окружения
set FORKED_BY_MULTIPROCESSING=1
celery -A avito_monitor worker --loglevel=info
```

### Проблема: Avito блокирует запросы (429)
**Решение:**
- Увеличьте интервал проверок в `settings.py`
- Используйте прокси
- Добавьте задержки между запросами

---

## 📱 Полезные команды

### Docker:
```bash
# Статус всех контейнеров
docker ps

# Логи контейнера
docker logs avito_redis

# Вход в контейнер
docker exec -it avito_redis sh

# Очистка неиспользуемых образов
docker system prune -f
```

### Python/Celery:
```bash
# Проверка задач
celery -A avito_monitor inspect active

# Очистка очереди
celery -A avito_monitor purge

# Статус worker
celery -A avito_monitor status
```

---

## 🎯 Результат

После выполнения всех шагов у вас будет работать:

- ✅ **Redis в Docker** - надежное хранилище
- ✅ **Django сервер** - веб-интерфейс на 8000 порту
- ✅ **Celery Worker** - выполнение задач парсинга
- ✅ **Celery Beat** - автоматические проверки каждые 30 минут
- ✅ **Автоматический мониторинг** Avito объявлений

Приложение готово к использованию! 🚀

---

## 📞 Поддержка

Если возникли проблемы:
1. Проверьте логи каждого компонента
2. Убедитесь, что все 3 терминала запущены
3. Проверьте статус Docker Desktop
4. Перезапустите все компоненты по очереди

**Удачи в использовании Avito Monitor!** 🎉

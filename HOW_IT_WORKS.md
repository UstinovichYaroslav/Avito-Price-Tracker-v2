# 🔍 Как работает Avito Monitor

Подробное описание архитектуры и принципов работы проекта от начала до конца.

## 📋 Содержание
- [Обзор архитектуры](#обзор-архитектуры)
- [Компоненты системы](#компоненты-системы)
- [Поток данных](#поток-данных)
- [Процесс парсинга](#процесс-парсинга)
- [Автоматизация](#автоматизация)
- [База данных](#база-данных)
- [Безопасность](#безопасность)

---

## 🏗️ Обзор архитектуры

### Схема системы:
```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Django Web   │    │     Redis       │    │  Celery Worker  │
│   Сервер       │◄──►│   Брокер        │◄──►│   Исполнитель    │
│  (порт 8000)   │    │  (порт 6379)   │    │   задач         │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         ▲                                               │
         │                                               ▼
┌─────────────────┐                         ┌─────────────────┐
│   Пользователь  │                         │   Avito.ru      │
│   (Браузер)    │                         │   (парсинг)    │
└─────────────────┘                         └─────────────────┘
```

### Основные технологии:
- **Backend:** Django 4.2.7 + Python 3.11+
- **Брокер сообщений:** Redis 7
- **Очередь задач:** Celery 5.3.6
- **Парсинг:** BeautifulSoup4 + Requests
- **База данных:** SQLite
- **Фронтенд:** Bootstrap 5 + HTML/CSS/JavaScript

---

## 🧩 Компоненты системы

### 1. Django Web Сервер
**Функции:**
- 🌐 Веб-интерфейс пользователя
- 👤 Аутентификация и авторизация
- 📝 CRUD операции для поисковых запросов
- 📊 Отображение статистики и объявлений
- 🔔 Управление уведомлениями

**Основные view:**
- `dashboard` - главная панель управления
- `search_queries` - управление запросами
- `ads_list` - список объявлений
- `notifications` - уведомления
- `check_search_now` - запуск проверки

### 2. Redis Брокер сообщений
**Функции:**
- 📦 Хранение очереди задач
- 💾 Сохранение результатов задач
- 🔄 Координация между процессами
- ⚡ Быстрая доставка сообщений

**Структура данных:**
```
redis://localhost:6379/0
├── celery (очередь задач)
├── celery-results (результаты)
└── celerybeat-schedule (расписание)
```

### 3. Celery Worker
**Функции:**
- ⚙️ Выполнение фоновых задач
- 🕷️ Парсинг Avito страниц
- 💾 Сохранение результатов в БД
- 🔄 Обработка ошибок и повторные попытки

**Основные задачи:**
- `check_search_query` - проверка одного запроса
- `check_all_active_searches` - проверка всех запросов
- `cleanup_old_notifications` - очистка уведомлений

### 4. Celery Beat (Планировщик)
**Функции:**
- ⏰ Создание задач по расписанию
- 📅 Автоматические проверки
- 🔄 Периодическая очистка

**Расписание:**
```python
CELERY_BEAT_SCHEDULE = {
    'check-all-searches': {
        'task': 'monitoring.tasks.check_all_active_searches',
        'schedule': crontab(minute='*/30'),  # Каждые 30 минут
    },
    'cleanup-notifications': {
        'task': 'monitoring.tasks.cleanup_old_notifications',
        'schedule': crontab(hour=2, minute=0),  # Ежедневно в 2:00
    },а
}
```

---

## 🌊 Поток данных

### 1. Создание поискового запроса
```
Пользователь ──► Django View ──► База данных
     │              │              │
     │              ▼              ▼
   Форма      Сохранение    SearchQuery
   запроса      валидация     модель
```

### 2. Автоматическая проверка
```
Celery Beat ──► Redis ──► Celery Worker ──► Avito.ru
    │            │              │              │
    │            ▼              ▼              ▼
  Создание    Очередь      Парсинг      HTTP запросы
  задачи       задач          страниц
```

### 3. Обработка результатов
```
Avito.ru ──► Worker ──► База данных ──► Пользователь
    │            │              │              │
    │            ▼              ▼              ▼
  HTML        Парсинг      AdItem        Веб-интерфейс
  страница     данных        модель        обновляется
```

---

## 🕷️ Процесс парсинга

### 1. HTTP Запрос к Avito
```python
# Формирование URL
url = f"https://www.avito.ru/all/{category}?q={query}"

# HTTP запрос с headers
response = requests.get(url, headers={
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
})
```

### 2. Парсинг HTML
```python
# BeautifulSoup парсинг
soup = BeautifulSoup(response.text, 'html.parser')

# Поиск объявлений
items = soup.find_all('div', {'data-item-id': True})

# Извлечение данных
for item in items:
    title = item.find('h3', class_='title').text.strip()
    price = item.find('span', class_='price').text.strip()
    url = item.find('a', class_='link')['href']
```

### 3. Сохранение в БД
```python
# Проверка на дубликаты
if not AdItem.objects.filter(avito_id=avito_id).exists():
    AdItem.objects.create(
        search_query=search_query,
        avito_id=avito_id,
        title=title,
        price=price,
        url=url,
        image_url=image_url,
        description=description,
        location=location,
        date_posted=timezone.now()
    )
```

### 4. Создание уведомлений
```python
# Уведомление о новом объявлении
if new_ads_count > 0:
    Notification.objects.create(
        user=search_query.user,
        message=f"Найдено {new_ads_count} новых объявлений по запросу '{search_query.name}'",
        notification_type='new_ads'
    )
```

---

## ⚙️ Автоматизация

### Полный цикл автоматизации:
```
1. Celery Beat создает задачу (каждые 30 минут)
   ↓
2. Задача попадает в Redis очередь
   ↓
3. Celery Worker забирает задачу
   ↓
4. Worker парсит Avito.ru
   ↓
5. Новые объявления сохраняются в БД
   ↓
6. Создаются уведомления
   ↓
7. Пользователь видит результаты в веб-интерфейсе
```

### Ручной запуск:
```
Пользователь нажимает "Проверить"
   ↓
Django View создает задачу Celery
   ↓
Задача выполняется Worker'ом
   ↓
Результаты отображаются пользователю
```

---

## 🗄️ База данных

### Модели данных:

#### 1. SearchQuery (Поисковые запросы)
```python
class SearchQuery(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)  # Название запроса
    url = models.URLField()              # URL для поиска
    max_price = models.DecimalField()       # Максимальная цена
    keywords = models.TextField()           # Ключевые слова
    is_active = models.BooleanField()      # Активность
    last_checked = models.DateTimeField()   # Последняя проверка
    created_at = models.DateTimeField()    # Дата создания
```

#### 2. AdItem (Объявления)
```python
class AdItem(models.Model):
    search_query = models.ForeignKey(SearchQuery, related_name='ads')
    avito_id = models.CharField()        # ID объявления на Avito
    title = models.CharField()           # Заголовок
    price = models.DecimalField()         # Цена
    url = models.URLField()            # URL объявления
    image_url = models.URLField()       # URL изображения
    description = models.TextField()      # Описание
    location = models.CharField()        # Местоположение
    date_posted = models.DateTimeField() # Дата публикации
    is_viewed = models.BooleanField()   # Просмотрено
    is_favorite = models.BooleanField()  # В избранном
```

#### 3. Notification (Уведомления)
```python
class Notification(models.Model):
    user = models.ForeignKey(User, related_name='notifications')
    message = models.TextField()         # Текст уведомления
    notification_type = models.CharField() # Тип уведомления
    is_read = models.BooleanField()      # Прочитано
    created_at = models.DateTimeField()   # Дата создания
```

### Связи между моделями:
```
User (1) ──► (N) SearchQuery (1) ──► (N) AdItem
  │                                        │
  └──► (N) Notification ──────────────────────┘
```

---

## 🔒 Безопасность

### 1. Аутентификация
- Django встроенная система аутентификации
- Хеширование паролей (bcrypt)
- CSRF защита форм
- Session based аутентификация

### 2. Авторизация
```python
@login_required  # Декоратор для защищенных страниц
def search_queries(request):
    queries = SearchQuery.objects.filter(user=request.user)
    # Только свои запросы
```

### 3. Защита от парсинга
- User-Agent ротация
- Задержки между запросами
- Обработка ошибок 429 (Too Many Requests)
- Повторные попытки с экспоненциальным backoff

### 4. Валидация данных
```python
# Django Forms валидация
class SearchQueryForm(forms.ModelForm):
    class Meta:
        model = SearchQuery
        fields = ['name', 'url', 'max_price', 'keywords']
    
    def clean_url(self):
        url = self.cleaned_data['url']
        if 'avito.ru' not in url:
            raise forms.ValidationError('URL должен содержать avito.ru')
        return url
```

---

## 📊 Мониторинг и логирование

### Логи системы:
```
Django:         HTTP запросы, ошибки, SQL запросы
Celery Worker:   Выполнение задач, парсинг, ошибки
Celery Beat:    Создание задач, расписание
Redis:          Подключения, операции с данными
```

### Метрики производительности:
- Время ответа Avito.ru
- Количество обработанных объявлений
- Частота ошибок 429
- Размер очереди задач

---

## 🔄 Жизненный цикл запроса

### От создания до автоматической проверки:
```
1. СОЗДАНИЕ
   Пользователь создает поисковый запрос
   ↓
   Сохраняется в SearchQuery таблице
   ↓

2. АКТИВАЦИЯ
   Запрос помечается как активный (is_active=True)
   ↓

3. ПЕРВАЯ ПРОВЕРКА
   Пользователь нажимает "Проверить"
   ↓
   Создается задача Celery
   ↓

4. АВТОМАТИЧЕСКИЕ ПРОВЕРКИ
   Celery Beat создает задачи каждые 30 минут
   ↓
   Worker проверяет все активные запросы
   ↓

5. НАКОПЛЕНИЕ ДАННЫХ
   Новые объявления добавляются в AdItem
   ↓
   Создаются уведомления
   ↓

6. МОНИТОРИНГ
   Пользователь отслеживает результаты
   ↓
   Управляет объявлениями (просмотр, избранное)
```

---

## 🎯 Преимущества архитектуры

### Масштабируемость:
- **Горизонтальная:** Добавление Worker'ов
- **Вертикальная:** Улучшение парсинга
- **Брокер:** Redis выдерживает большие нагрузки

### Надежность:
- **Отказоустойчивость:** Повторные попытки
- **Консистентность:** ACID транзакции Django
- **Мониторинг:** Логи всех компонентов

### Производительность:
- **Асинхронность:** Фоновые задачи не блокируют UI
- **Кэширование:** Redis для быстрых операций
- **Оптимизация:** Выборки только нужных данных

---

## 🚀 Будущие улучшения

### Возможные доработки:
1. **Прокси:** Обход блокировок IP
2. **Email уведомления:** Рассылка результатов
3. **API:** RESTful API для мобильных приложений
4. **Аналитика:** Статистика по ценам и запросам
5. **Машинное обучение:** Предсказание цен

### Технологический стек:
- **База данных:** PostgreSQL для продакшена
- **Кэширование:** Memcached + Redis
- **Мониторинг:** Prometheus + Grafana
- **Контейнеры:** Docker + Kubernetes

---

## 📝 Заключение

Avito Monitor - это полноценная система мониторинга объявлений с:
- 🔄 **Автоматизацией** - не требует постоянного вмешательства
- 🛡️ **Надежностью** - обработка ошибок и повторные попытки  
- 📊 **Удобством** - интуитивный веб-интерфейс
- ⚡ **Производительностью** - асинхронная обработка задач

Система готова к использованию и может масштабироваться под большие нагрузки! 🎉

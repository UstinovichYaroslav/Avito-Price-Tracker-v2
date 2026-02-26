from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class SearchQuery(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='search_queries')
    name = models.CharField(max_length=200, verbose_name='Название поиска')
    url = models.URLField(verbose_name='URL поиска Avito')
    max_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Максимальная цена')
    keywords = models.CharField(max_length=500, blank=True, verbose_name='Ключевые слова')
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создан')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Обновлен')
    last_checked = models.DateTimeField(null=True, blank=True, verbose_name='Последняя проверка')

    class Meta:
        verbose_name = 'Поисковый запрос'
        verbose_name_plural = 'Поисковые запросы'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} - {self.user.username}'


class AdItem(models.Model):
    search_query = models.ForeignKey(SearchQuery, on_delete=models.CASCADE, related_name='ads')
    avito_id = models.CharField(max_length=100, unique=True, verbose_name='ID объявления на Avito')
    title = models.CharField(max_length=500, verbose_name='Заголовок')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена')
    url = models.URLField(verbose_name='URL объявления')
    image_url = models.URLField(blank=True, verbose_name='URL изображения')
    description = models.TextField(blank=True, verbose_name='Описание')
    location = models.CharField(max_length=200, blank=True, verbose_name='Местоположение')
    date_posted = models.DateTimeField(verbose_name='Дата публикации')
    is_viewed = models.BooleanField(default=False, verbose_name='Просмотрено')
    is_favorite = models.BooleanField(default=False, verbose_name='В избранном')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Добавлено в систему')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Обновлено')

    class Meta:
        verbose_name = 'Объявление'
        verbose_name_plural = 'Объявления'
        ordering = ['-date_posted']

    def __str__(self):
        return f'{self.title} - {self.price} руб.'


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    ad_item = models.ForeignKey(AdItem, on_delete=models.CASCADE, related_name='notifications')
    message = models.TextField(verbose_name='Сообщение')
    is_read = models.BooleanField(default=False, verbose_name='Прочитано')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создано')

    class Meta:
        verbose_name = 'Уведомление'
        verbose_name_plural = 'Уведомления'
        ordering = ['-created_at']

    def __str__(self):
        return f'Уведомление для {self.user.username} - {self.ad_item.title}'

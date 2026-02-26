from django.contrib import admin
from .models import SearchQuery, AdItem, Notification


@admin.register(SearchQuery)
class SearchQueryAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'max_price', 'is_active', 'created_at', 'last_checked']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'user__username']
    readonly_fields = ['created_at', 'updated_at', 'last_checked']


@admin.register(AdItem)
class AdItemAdmin(admin.ModelAdmin):
    list_display = ['title', 'price', 'search_query', 'location', 'is_viewed', 'date_posted']
    list_filter = ['is_viewed', 'is_favorite', 'date_posted']
    search_fields = ['title', 'location', 'search_query__name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'ad_item', 'is_read', 'created_at']
    list_filter = ['is_read', 'created_at']
    search_fields = ['user__username', 'ad_item__title']
    readonly_fields = ['created_at']

from celery import shared_task
from django.utils import timezone
from .models import SearchQuery, AdItem, Notification
from .avito_parser import AvitoParser
import logging

logger = logging.getLogger(__name__)


@shared_task
def check_search_query(search_query_id):
    try:
        search_query = SearchQuery.objects.get(id=search_query_id)
        parser = AvitoParser()
        
        # Получаем объявления с Avito
        ads_data = parser.parse_search_page(
            search_query.url,
            max_price=search_query.max_price,
            keywords=search_query.keywords
        )
        
        new_ads_count = 0
        
        for ad_data in ads_data:
            # Проверяем, существует ли уже такое объявление
            existing_ad = AdItem.objects.filter(
                avito_id=ad_data['avito_id'],
                search_query=search_query
            ).first()
            
            if not existing_ad:
                # Создаем новое объявление
                ad = AdItem.objects.create(
                    search_query=search_query,
                    avito_id=ad_data['avito_id'],
                    title=ad_data['title'],
                    price=ad_data['price'],
                    url=ad_data['url'],
                    image_url=ad_data['image_url'],
                    location=ad_data['location'],
                    date_posted=ad_data['date_posted'],
                    description=ad_data['description']
                )
                
                # Получаем детальное описание
                try:
                    details = parser.get_ad_details(ad_data['url'])
                    ad.description = details.get('description', '')
                    ad.save()
                except Exception as e:
                    logger.error(f"Error getting ad details: {e}")
                
                # Создаем уведомление
                Notification.objects.create(
                    user=search_query.user,
                    ad_item=ad,
                    message=f'Найдено новое объявление: {ad.title} за {ad.price} руб.'
                )
                
                new_ads_count += 1
        
        # Обновляем время последней проверки
        search_query.last_checked = timezone.now()
        search_query.save()
        
        logger.info(f"Checked search query {search_query_id}, found {new_ads_count} new ads")
        return f"Found {new_ads_count} new ads"
        
    except SearchQuery.DoesNotExist:
        logger.error(f"Search query {search_query_id} does not exist")
        return "Search query not found"
    except Exception as e:
        logger.error(f"Error checking search query {search_query_id}: {e}")
        return f"Error: {str(e)}"


@shared_task
def check_all_active_searches():
    try:
        active_queries = SearchQuery.objects.filter(is_active=True)
        results = []
        
        for query in active_queries:
            try:
                result = check_search_query.delay(query.id)
                results.append(f"Started checking query {query.id}")
            except Exception as e:
                results.append(f"Failed to start checking query {query.id}: {e}")
        
        return results
        
    except Exception as e:
        logger.error(f"Error in check_all_active_searches: {e}")
        return f"Error: {str(e)}"


@shared_task
def cleanup_old_notifications():
    try:
        # Удаляем уведомления старше 30 дней
        from datetime import timedelta
        cutoff_date = timezone.now() - timedelta(days=30)
        
        deleted_count = Notification.objects.filter(
            created_at__lt=cutoff_date,
            is_read=True
        ).delete()[0]
        
        logger.info(f"Deleted {deleted_count} old notifications")
        return f"Deleted {deleted_count} old notifications"
        
    except Exception as e:
        logger.error(f"Error in cleanup_old_notifications: {e}")
        return f"Error: {str(e)}"

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import re
from datetime import datetime
import time
import logging

logger = logging.getLogger(__name__)


class AvitoParser:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'ru-RU,ru;q=0.8,en-US;q=0.5,en;q=0.3',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })

    def parse_search_page(self, url, max_price=None, keywords=None):
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            # Используем встроенный парсер 'html.parser' вместо lxml
            soup = BeautifulSoup(response.content, 'html.parser')
            ads = []
            
            # Ищем карточки объявлений по разным селекторам
            ad_items = soup.find_all('div', {'data-item-id': True})
            if not ad_items:
                # Альтернативный поиск
                ad_items = soup.find_all('div', class_='iva-item-body')
            
            for item in ad_items:
                try:
                    ad_data = self._extract_ad_data(item, max_price, keywords)
                    if ad_data:
                        ads.append(ad_data)
                except Exception as e:
                    logger.error(f"Error parsing ad item: {e}")
                    continue
            
            return ads
            
        except requests.RequestException as e:
            logger.error(f"Error fetching page {url}: {e}")
            return []
        except Exception as e:
            logger.error(f"Error parsing search page: {e}")
            return []

    def _extract_ad_data(self, item, max_price=None, keywords=None):
        try:
            # ID объявления
            avito_id = item.get('data-item-id')
            if not avito_id:
                # Альтернативный способ получения ID
                link_elem = item.find('a', href=True)
                if link_elem:
                    href = link_elem['href']
                    if '_' in href:
                        avito_id = href.split('_')[-1].split('?')[0]
                else:
                    return None
            
            # Заголовок
            title_elem = item.find('h3') or item.find('a', {'data-marker': 'item-title'})
            if not title_elem:
                # Альтернативный поиск заголовка
                title_elem = item.find('div', class_='iva-item-title')
            if not title_elem:
                return None
            
            title = title_elem.get_text(strip=True) if hasattr(title_elem, 'get_text') else str(title_elem).strip()
            
            # Ссылка
            link_elem = item.find('a', href=True)
            if not link_elem:
                return None
            
            relative_url = link_elem['href']
            full_url = urljoin('https://www.avito.ru', relative_url)
            
            # Цена
            price = self._extract_price(item)
            if price is None:
                return None
            
            # Проверка максимальной цены
            if max_price and price > max_price:
                return None
            
            # Проверка ключевых слов
            if keywords and not self._check_keywords(title, keywords):
                return None
            
            # Изображение
            image_elem = item.find('img')
            image_url = image_elem['src'] if image_elem else ''
            
            # Местоположение
            location_elem = item.find('div', {'data-marker': 'item-address'}) or item.find('span', class_='geo-address')
            if not location_elem:
                # Альтернативный поиск местоположения
                location_elem = item.find('div', class_='iva-item-address')
            location = location_elem.get_text(strip=True) if location_elem else ''
            
            # Дата публикации
            date_elem = item.find('div', {'data-marker': 'item-date'}) or item.find('span', class_='date-text')
            if not date_elem:
                # Альтернативный поиск даты
                date_elem = item.find('div', class_='iva-item-date')
            date_str = date_elem.get_text(strip=True) if date_elem else ''
            date_posted = self._parse_date(date_str)
            
            return {
                'avito_id': avito_id,
                'title': title,
                'price': price,
                'url': full_url,
                'image_url': image_url,
                'location': location,
                'date_posted': date_posted,
                'description': ''  # Будет заполнено при детальном парсинге
            }
            
        except Exception as e:
            logger.error(f"Error extracting ad data: {e}")
            return None

    def _extract_price(self, item):
        try:
            # Попытка найти цену через мета-теги
            price_elem = item.find('meta', {'itemprop': 'price'})
            if price_elem:
                price_text = price_elem.get('content', '').replace(' ', '').replace('₽', '')
                return float(price_text) if price_text else None
            
            # Альтернативный способ поиска цены
            price_elem = item.find('span', {'data-marker': 'item-price'})
            if not price_elem:
                # Еще один альтернативный способ
                price_elem = item.find('div', class_='iva-item-price')
            
            if price_elem:
                price_text = price_elem.get_text(strip=True) if hasattr(price_elem, 'get_text') else str(price_elem).strip()
                price_text = price_text.replace(' ', '').replace('₽', '').replace('руб.', '')
                # Удаляем текст вроде "Цена:"
                price_text = re.sub(r'[^\d.]', '', price_text)
                return float(price_text) if price_text else None
            
            return None
        except:
            return None

    def _check_keywords(self, title, keywords):
        if not keywords:
            return True
        
        title_lower = title.lower()
        keyword_list = [k.strip().lower() for k in keywords.split(',')]
        
        return any(keyword in title_lower for keyword in keyword_list)

    def _parse_date(self, date_str):
        try:
            now = datetime.now()
            
            if 'сегодня' in date_str.lower():
                time_part = date_str.lower().replace('сегодня', '').strip()
                if ':' in time_part:
                    hours, minutes = map(int, time_part.split(':'))
                    return now.replace(hour=hours, minute=minutes, second=0, microsecond=0)
                else:
                    return now.replace(hour=12, minute=0, second=0, microsecond=0)
            
            elif 'вчера' in date_str.lower():
                return now.replace(hour=12, minute=0, second=0, microsecond=0).replace(day=now.day - 1)
            
            else:
                # Попытка парсинга других форматов даты
                return now
            
        except:
            return datetime.now()

    def get_ad_details(self, url):
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Описание
            desc_elem = soup.find('div', {'data-marker': 'item-description'})
            if not desc_elem:
                # Альтернативный поиск описания
                desc_elem = soup.find('div', class_='item-description')
            
            description = desc_elem.get_text(strip=True) if desc_elem else ''
            
            return {'description': description}
            
        except Exception as e:
            logger.error(f"Error getting ad details from {url}: {e}")
            return {'description': ''}

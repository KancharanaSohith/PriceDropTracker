from abc import ABC, abstractmethod
from typing import List, Dict
import requests
from bs4 import BeautifulSoup
import time
import random
from urllib.parse import quote_plus
import logging
import urllib3

# Disable SSL warnings for development (optional)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

logger = logging.getLogger(__name__)

class BaseScraper(ABC):
    """Base class for all web scrapers"""
    
    def __init__(self, name: str):
        self.name = name
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-IN,en-US,en;q=0.9,hi;q=0.8',  # Indian locale preference
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
    
    def _get_page(self, url: str, retries: int = 3) -> BeautifulSoup:
        """Fetch and parse a webpage"""
        for attempt in range(retries):
            try:
                # Random delay to avoid rate limiting
                time.sleep(random.uniform(1, 3))
                
                # Try with SSL verification first, fallback to unverified if it fails
                try:
                    response = self.session.get(url, timeout=10, verify=True)
                except requests.exceptions.SSLError:
                    # If SSL verification fails, try without verification (for development)
                    logger.warning(f"SSL verification failed, retrying without verification for {url}")
                    response = self.session.get(url, timeout=10, verify=False)
                
                response.raise_for_status()
                
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Debug: Log page title to verify we got content
                title = soup.find('title')
                if title:
                    logger.debug(f"Page title: {title.get_text(strip=True)[:100]}")
                
                # Debug: Check if page seems empty (common with JS-rendered sites)
                body_text = soup.get_text()
                if len(body_text) < 500:
                    logger.warning(f"Page content seems minimal ({len(body_text)} chars) - might be JavaScript-rendered")
                
                return soup
            
            except requests.RequestException as e:
                logger.warning(f"Attempt {attempt + 1} failed for {url}: {str(e)}")
                if attempt == retries - 1:
                    # Last attempt: try without SSL verification
                    try:
                        logger.warning(f"Final attempt without SSL verification for {url}")
                        response = self.session.get(url, timeout=10, verify=False)
                        response.raise_for_status()
                        soup = BeautifulSoup(response.content, 'html.parser')
                        return soup
                    except Exception as final_error:
                        logger.error(f"All attempts failed for {url}: {str(final_error)}")
                        raise
                time.sleep(2 ** attempt)  # Exponential backoff
        
        return None
    
    def _extract_price(self, price_text: str) -> float:
        """Extract numeric price from text (handles Indian Rupee format)"""
        if not price_text:
            return 0.0
        
        # Remove currency symbols (₹, $, Rs, etc.) and extract numbers
        import re
        # Remove common currency symbols and text
        price_str = re.sub(r'[₹$Rs\s]', '', price_text, flags=re.IGNORECASE)
        # Remove commas (Indian number format uses commas for thousands)
        price_str = price_str.replace(',', '')
        # Extract only digits and decimal point
        price_str = re.sub(r'[^\d.]', '', price_str)
        
        try:
            return float(price_str)
        except ValueError:
            return 0.0
    
    def _calculate_discount_percent(self, original_price: float, discounted_price: float) -> float:
        """Calculate discount percentage"""
        if original_price <= 0:
            return 0.0
        discount = ((original_price - discounted_price) / original_price) * 100
        return round(discount, 2)
    
    @abstractmethod
    def scrape(self, category: str, search_terms: List[str]) -> List[Dict]:
        """
        Scrape deals for given category and search terms
        Returns list of deal dictionaries with:
        - title: str
        - price: float
        - original_price: float (optional)
        - discount_percent: float
        - url: str
        - image_url: str (optional)
        - source: str
        - category: str
        """
        pass
    
    def _create_deal(self, title: str, price: float, url: str, 
                    original_price: float = None, image_url: str = None,
                    category: str = None) -> Dict:
        """Create a standardized deal dictionary"""
        discount_percent = 0.0
        if original_price and original_price > price:
            discount_percent = self._calculate_discount_percent(original_price, price)
        
        return {
            'title': title.strip(),
            'price': round(price, 2),
            'original_price': round(original_price, 2) if original_price else None,
            'discount_percent': discount_percent,
            'url': url,
            'image_url': image_url or '',
            'source': self.name,
            'category': category or 'general'
        }


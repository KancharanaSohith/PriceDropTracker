from scrapers.base_scraper import BaseScraper
from scrapers.selenium_scraper import SeleniumHelper, SELENIUM_AVAILABLE
from typing import List, Dict
from urllib.parse import quote_plus
import logging
import re

logger = logging.getLogger(__name__)

class AjioScraper(BaseScraper):
    """Scraper for Ajio deals"""
    
    def __init__(self):
        super().__init__("Ajio")
        self.base_url = "https://www.ajio.com"
        self.use_selenium = SELENIUM_AVAILABLE
        self.selenium_helper = None
        if self.use_selenium:
            try:
                self.selenium_helper = SeleniumHelper("Ajio")
                if self.selenium_helper.driver is None:
                    self.use_selenium = False
                    logger.info("Selenium not available - will use BeautifulSoup for Ajio scraping")
            except Exception as e:
                logger.warning(f"Could not initialize Selenium for Ajio: {str(e)}")
                self.use_selenium = False
                logger.info("Will use BeautifulSoup (requests) for Ajio scraping")
    
    def scrape(self, category: str, search_terms: List[str]) -> List[Dict]:
        """Scrape Ajio deals"""
        deals = []
        
        for term in search_terms[:2]:
            try:
                # Ajio search URL
                search_url = f"{self.base_url}/search/{quote_plus(term)}"
                
                # Use Selenium if available (for JavaScript-rendered content)
                if self.use_selenium and self.selenium_helper and self.selenium_helper.driver:
                    logger.info(f"Using Selenium to scrape Ajio: {term}")
                    soup = self.selenium_helper._get_page_selenium(search_url, wait_time=5)
                else:
                    logger.info(f"Using BeautifulSoup (requests) to scrape Ajio: {term}")
                    soup = self._get_page(search_url)
                
                if not soup:
                    logger.warning(f"Failed to get page content for Ajio: {term}")
                    continue
                
                # Find product containers - Ajio uses different selectors
                products = soup.find_all('div', class_='item rilrtl-products-list__item')
                if len(products) == 0:
                    products = soup.find_all('div', class_='items')
                if len(products) == 0:
                    products = soup.find_all('div', {'data-testid': 'product'})
                if len(products) == 0:
                    logger.warning(f"No products found for Ajio '{term}' - trying more selectors")
                    products = soup.find_all('a', {'href': re.compile(r'/.*/p/')})  # Product links
                
                logger.info(f"Found {len(products)} products for Ajio '{term}'")
                
                for product in products[:10]:
                    try:
                        # Extract title
                        title_elem = product.find('div', class_='nameCls') or \
                                    product.find('div', class_='brand') or \
                                    product.find('a', class_='rilrtl-products-list__link')
                        
                        if not title_elem:
                            continue
                        
                        # Get brand and product name
                        brand_elem = product.find('div', class_='brand')
                        name_elem = product.find('div', class_='nameCls')
                        
                        if brand_elem and name_elem:
                            title = f"{brand_elem.get_text(strip=True)} {name_elem.get_text(strip=True)}"
                        else:
                            title = title_elem.get_text(strip=True)
                        
                        # Extract price
                        price_elem = product.find('span', class_='price') or \
                                    product.find('div', class_='price') or \
                                    product.find('span', class_='prod-sp')
                        
                        if not price_elem:
                            continue
                        
                        price_text = price_elem.get_text(strip=True)
                        price = self._extract_price(price_text)
                        
                        # Extract original price
                        original_price_elem = product.find('span', class_='orginal-price') or \
                                            product.find('span', class_='striked-text') or \
                                            product.find('span', class_='prod-sp')
                        original_price = None
                        
                        if original_price_elem:
                            original_price_text = original_price_elem.get_text(strip=True)
                            original_price = self._extract_price(original_price_text)
                        
                        # Extract discount percentage
                        discount_elem = product.find('span', class_='discount') or \
                                      product.find('div', class_='offer')
                        discount_percent = 0.0
                        if discount_elem:
                            discount_text = discount_elem.get_text()
                            discount_match = re.search(r'(\d+)%', discount_text)
                            if discount_match:
                                discount_percent = float(discount_match.group(1))
                        
                        # Extract URL
                        link_elem = product.find('a', href=True)
                        if not link_elem:
                            continue
                        
                        relative_url = link_elem.get('href', '')
                        url = f"{self.base_url}{relative_url}" if relative_url.startswith('/') else relative_url
                        
                        # Extract image
                        img_elem = product.find('img', class_='rilrtl-lazy-img') or \
                                  product.find('img', {'src': True})
                        image_url = img_elem.get('src', '') or img_elem.get('data-src', '') if img_elem else ''
                        
                        # Calculate original price if not available but discount is
                        if not original_price and discount_percent > 0 and price > 0:
                            original_price = price / (1 - discount_percent / 100)
                        
                        # Include items - for debugging, include all products
                        include_product = False
                        if (original_price and original_price > price) or discount_percent > 0:
                            include_product = True
                        else:
                            # For debugging: include all products
                            include_product = True
                            logger.debug(f"Ajio product without discount: {title[:50]} - ₹{price}")
                        
                        if include_product:
                            deal = self._create_deal(
                                title=title,
                                price=price,
                                original_price=original_price,
                                url=url,
                                image_url=image_url,
                                category=category
                            )
                            if discount_percent > 0:
                                deal['discount_percent'] = discount_percent
                            deals.append(deal)
                            logger.debug(f"Added Ajio deal: {title[:50]} - ₹{price}")
                    
                    except Exception as e:
                        logger.warning(f"Error parsing Ajio product: {str(e)}")
                        continue
            
            except Exception as e:
                logger.error(f"Error scraping Ajio for term '{term}': {str(e)}")
                continue
        
        logger.info(f"Ajio scraper found {len(deals)} deals for category {category}")
        return deals


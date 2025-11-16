from scrapers.base_scraper import BaseScraper
from scrapers.selenium_scraper import SeleniumHelper, SELENIUM_AVAILABLE
from typing import List, Dict
from urllib.parse import quote_plus
import logging
import re

logger = logging.getLogger(__name__)

class MyntraScraper(BaseScraper):
    """Scraper for Myntra deals"""
    
    def __init__(self):
        super().__init__("Myntra")
        self.base_url = "https://www.myntra.com"
        self.use_selenium = SELENIUM_AVAILABLE
        self.selenium_helper = None
        if self.use_selenium:
            try:
                self.selenium_helper = SeleniumHelper("Myntra")
                if self.selenium_helper.driver is None:
                    self.use_selenium = False
                    logger.info("Selenium not available - will use BeautifulSoup for Myntra scraping")
            except Exception as e:
                logger.warning(f"Could not initialize Selenium for Myntra: {str(e)}")
                self.use_selenium = False
                logger.info("Will use BeautifulSoup (requests) for Myntra scraping")
    
    def scrape(self, category: str, search_terms: List[str]) -> List[Dict]:
        """Scrape Myntra deals"""
        deals = []
        
        for term in search_terms[:2]:
            try:
                # Myntra search URL
                search_url = f"{self.base_url}/{quote_plus(term)}"
                
                # Use Selenium if available (for JavaScript-rendered content)
                if self.use_selenium and self.selenium_helper and self.selenium_helper.driver:
                    logger.info(f"Using Selenium to scrape Myntra: {term}")
                    soup = self.selenium_helper._get_page_selenium(search_url, wait_time=5)
                else:
                    logger.info(f"Using BeautifulSoup (requests) to scrape Myntra: {term}")
                    soup = self._get_page(search_url)
                
                if not soup:
                    logger.warning(f"Failed to get page content for Myntra: {term}")
                    continue
                
                # Find product containers - Myntra uses different class names
                products = soup.find_all('li', class_='product-base')
                if len(products) == 0:
                    products = soup.find_all('div', class_='product-base')
                if len(products) == 0:
                    products = soup.find_all('div', {'data-id': True})
                if len(products) == 0:
                    logger.warning(f"No products found for Myntra '{term}' - trying more selectors")
                    products = soup.find_all('a', {'href': re.compile(r'/.*-p/')})  # Product links
                
                logger.info(f"Found {len(products)} products for Myntra '{term}'")
                
                for product in products[:10]:
                    try:
                        # Extract title
                        title_elem = product.find('h3', class_='product-brand') or \
                                    product.find('h4', class_='product-product') or \
                                    product.find('div', class_='product-productMetaInfo')
                        
                        if not title_elem:
                            continue
                        
                        # Get brand and product name
                        brand_elem = product.find('h3', class_='product-brand')
                        product_elem = product.find('h4', class_='product-product')
                        
                        if brand_elem and product_elem:
                            title = f"{brand_elem.get_text(strip=True)} {product_elem.get_text(strip=True)}"
                        else:
                            title = title_elem.get_text(strip=True)
                        
                        # Extract price
                        price_elem = product.find('span', class_='product-discountedPrice') or \
                                    product.find('div', class_='product-price') or \
                                    product.find('span', class_='product-strike')
                        
                        if not price_elem:
                            continue
                        
                        price_text = price_elem.get_text(strip=True)
                        price = self._extract_price(price_text)
                        
                        # Extract original price
                        original_price_elem = product.find('span', class_='product-strike') or \
                                            product.find('span', class_='product-discountPercentage')
                        original_price = None
                        
                        if original_price_elem:
                            original_price_text = original_price_elem.get_text(strip=True)
                            original_price = self._extract_price(original_price_text)
                        
                        # Extract discount percentage
                        discount_elem = product.find('span', class_='product-discountPercentage')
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
                        img_elem = product.find('img', class_='img-responsive') or \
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
                            logger.debug(f"Myntra product without discount: {title[:50]} - ₹{price}")
                        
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
                            logger.debug(f"Added Myntra deal: {title[:50]} - ₹{price}")
                    
                    except Exception as e:
                        logger.warning(f"Error parsing Myntra product: {str(e)}")
                        continue
            
            except Exception as e:
                logger.error(f"Error scraping Myntra for term '{term}': {str(e)}")
                continue
        
        logger.info(f"Myntra scraper found {len(deals)} deals for category {category}")
        return deals


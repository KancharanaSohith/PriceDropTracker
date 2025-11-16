from scrapers.base_scraper import BaseScraper
from scrapers.selenium_scraper import SeleniumHelper, SELENIUM_AVAILABLE
from typing import List, Dict
from urllib.parse import quote_plus
import logging
import re

logger = logging.getLogger(__name__)

class FlipkartScraper(BaseScraper):
    """Scraper for Flipkart deals"""
    
    def __init__(self):
        super().__init__("Flipkart")
        self.base_url = "https://www.flipkart.com/search"
        self.use_selenium = SELENIUM_AVAILABLE
        self.selenium_helper = None
        if self.use_selenium:
            try:
                self.selenium_helper = SeleniumHelper("Flipkart")
                if self.selenium_helper.driver is None:
                    self.use_selenium = False
                    logger.info("Selenium not available - will use BeautifulSoup for Flipkart scraping")
            except Exception as e:
                logger.warning(f"Could not initialize Selenium for Flipkart: {str(e)}")
                self.use_selenium = False
                logger.info("Will use BeautifulSoup (requests) for Flipkart scraping")
    
    def scrape(self, category: str, search_terms: List[str]) -> List[Dict]:
        """Scrape Flipkart deals"""
        deals = []
        
        for term in search_terms[:2]:
            try:
                params = {
                    'q': term,
                    'otracker': 'search',
                    'otracker1': 'search',
                    'marketplace': 'FLIPKART',
                    'as-show': 'on',
                    'as': 'off'
                }
                
                url = f"{self.base_url}?q={quote_plus(term)}"
                
                # Use Selenium if available (for JavaScript-rendered content)
                if self.use_selenium and self.selenium_helper and self.selenium_helper.driver:
                    logger.info(f"Using Selenium to scrape Flipkart: {term}")
                    soup = self.selenium_helper._get_page_selenium(url, wait_time=5)
                else:
                    logger.info(f"Using BeautifulSoup (requests) to scrape Flipkart: {term}")
                    soup = self._get_page(url)
                
                if not soup:
                    logger.warning(f"Failed to get page content for Flipkart: {term}")
                    continue
                
                # Find product containers - try multiple selectors
                products = soup.find_all('div', {'data-id': True})
                if len(products) == 0:
                    products = soup.find_all('div', class_='_1AtVbE')
                if len(products) == 0:
                    products = soup.find_all('div', class_='_2kHMtA')  # Alternative selector
                if len(products) == 0:
                    logger.warning(f"No products found for Flipkart '{term}' - trying more selectors")
                    products = soup.find_all('a', {'href': re.compile(r'/p/')})  # Product links
                
                logger.info(f"Found {len(products)} products for Flipkart '{term}'")
                
                for product in products[:10]:
                    try:
                        # Extract title
                        title_elem = product.find('a', class_='IRpwTa') or \
                                    product.find('div', class_='_4rR01T') or \
                                    product.find('a', class_='s1Q9rs')
                        
                        if not title_elem:
                            continue
                        
                        title = title_elem.get_text(strip=True)
                        
                        # Extract price
                        price_elem = product.find('div', class_='_30jeq3') or \
                                    product.find('div', class_='_30jeq3 _1_WHN1')
                        
                        if not price_elem:
                            continue
                        
                        price = self._extract_price(price_elem.get_text())
                        
                        # Extract original price
                        original_price_elem = product.find('div', class_='_3I9_wc') or \
                                            product.find('div', class_='_3I9_wc _27UcVY')
                        original_price = None
                        if original_price_elem:
                            original_price = self._extract_price(original_price_elem.get_text())
                        
                        # Extract discount percentage
                        discount_elem = product.find('div', class_='_3Ay6Sb') or \
                                      product.find('span', class_='_2P2lne')
                        discount_percent = 0.0
                        if discount_elem:
                            discount_text = discount_elem.get_text()
                            import re
                            discount_match = re.search(r'(\d+)%', discount_text)
                            if discount_match:
                                discount_percent = float(discount_match.group(1))
                        
                        # Extract URL
                        link_elem = product.find('a')
                        if not link_elem:
                            continue
                        
                        relative_url = link_elem.get('href', '')
                        url = f"https://www.flipkart.com{relative_url}" if relative_url.startswith('/') else relative_url
                        
                        # Extract image
                        img_elem = product.find('img', class_='_396cs4') or \
                                  product.find('img', class_='_2r_T1I')
                        image_url = img_elem.get('src', '') if img_elem else ''
                        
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
                            logger.debug(f"Flipkart product without discount: {title[:50]} - ₹{price}")
                        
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
                            logger.debug(f"Added Flipkart deal: {title[:50]} - ₹{price}")
                    
                    except Exception as e:
                        logger.warning(f"Error parsing Flipkart product: {str(e)}")
                        continue
            
            except Exception as e:
                logger.error(f"Error scraping Flipkart for term '{term}': {str(e)}")
                continue
        
        logger.info(f"Flipkart scraper found {len(deals)} deals for category {category}")
        return deals


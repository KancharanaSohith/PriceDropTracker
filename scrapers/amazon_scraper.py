from scrapers.base_scraper import BaseScraper
from scrapers.selenium_scraper import SeleniumHelper, SELENIUM_AVAILABLE
from typing import List, Dict
from urllib.parse import quote_plus
import logging
import re

logger = logging.getLogger(__name__)

class AmazonScraper(BaseScraper):
    """Scraper for Amazon India deals"""
    
    def __init__(self):
        super().__init__("Amazon India")
        self.base_url = "https://www.amazon.in/s"
        self.use_selenium = SELENIUM_AVAILABLE
        self.selenium_helper = None
        if self.use_selenium:
            try:
                self.selenium_helper = SeleniumHelper("Amazon India")
                # Check if driver was actually initialized
                if self.selenium_helper.driver is None:
                    self.use_selenium = False
                    logger.info("Selenium not available - will use BeautifulSoup for Amazon scraping")
            except Exception as e:
                logger.warning(f"Could not initialize Selenium for Amazon: {str(e)}")
                self.use_selenium = False
                logger.info("Will use BeautifulSoup (requests) for Amazon scraping")
    
    def scrape(self, category: str, search_terms: List[str]) -> List[Dict]:
        """Scrape Amazon deals"""
        deals = []
        
        for term in search_terms[:2]:  # Limit to 2 terms per category to avoid rate limiting
            try:
                # Search for deals with discount on Amazon India
                search_query = f"{term} deals discount"
                # Add location parameter for India
                url = f"{self.base_url}?k={quote_plus(search_query)}&ref=sr_pg_1"
                
                # Use Selenium if available (for JavaScript-rendered content)
                if self.use_selenium and self.selenium_helper and self.selenium_helper.driver:
                    logger.info(f"Using Selenium to scrape: {term}")
                    soup = self.selenium_helper._get_page_selenium(url, wait_time=5)
                else:
                    logger.info(f"Using BeautifulSoup (requests) to scrape: {term}")
                    soup = self._get_page(url)
                
                if not soup:
                    logger.warning(f"Failed to get page content for: {term}")
                    continue
                
                # Debug: Check if we found products
                products = soup.find_all('div', {'data-component-type': 's-search-result'})
                if len(products) == 0:
                    logger.warning(f"No products found for '{term}' - trying alternative selectors")
                    # Try alternative selectors
                    products = soup.find_all('div', class_='s-result-item')
                    if len(products) == 0:
                        products = soup.find_all('div', {'data-asin': True})
                    if len(products) == 0:
                        logger.warning(f"Still no products found. Page might be blocked or structure changed.")
                        logger.debug(f"Page title: {soup.find('title').get_text() if soup.find('title') else 'No title'}")
                        continue
                
                logger.info(f"Found {len(products)} products for '{term}'")
                
                for product in products[:10]:  # Limit to 10 products per search
                    try:
                        # Extract title - try multiple selectors
                        title_elem = (product.find('h2', class_='a-size-mini') or 
                                     product.find('h2', class_='a-size-base-plus') or
                                     product.find('h2', class_='a-size-base') or
                                     product.find('h2'))
                        
                        if not title_elem:
                            logger.debug("No title element found for product")
                            continue
                        
                        title_link = title_elem.find('a')
                        if title_link:
                            title = title_link.get_text(strip=True)
                        else:
                            title = title_elem.get_text(strip=True)
                        
                        if not title:
                            continue
                        
                        # Extract price - try multiple selectors
                        price_elem = (product.find('span', class_='a-price-whole') or
                                     product.find('span', class_='a-price') or
                                     product.find('span', {'data-a-color': 'base'}))
                        
                        price_fraction = product.find('span', class_='a-price-fraction')
                        
                        price = None
                        if price_elem:
                            price_text = price_elem.get_text(strip=True)
                            if price_fraction:
                                price_text += '.' + price_fraction.get_text(strip=True)
                            price = self._extract_price(price_text)
                        
                        # Also try finding price in a-offscreen span
                        if not price or price == 0:
                            offscreen_price = product.find('span', class_='a-offscreen')
                            if offscreen_price:
                                price = self._extract_price(offscreen_price.get_text())
                        
                        if not price or price == 0:
                            logger.debug(f"No price found for product: {title[:50]}")
                            continue
                        
                        # Extract original price (if available) - try multiple selectors
                        original_price = None
                        original_price_elem = (product.find('span', class_='a-price a-text-price') or
                                              product.find('span', class_='a-text-price') or
                                              product.find('span', class_='basisPrice'))
                        
                        if original_price_elem:
                            original_price_span = original_price_elem.find('span', class_='a-offscreen')
                            if original_price_span:
                                original_price = self._extract_price(original_price_span.get_text())
                            else:
                                # Try extracting from text directly
                                original_price = self._extract_price(original_price_elem.get_text())
                        
                        # Check for discount badge/percentage
                        discount_percent = 0.0
                        discount_badge = (product.find('span', class_='a-badge-text') or
                                         product.find('span', string=re.compile(r'\d+%')))
                        if discount_badge:
                            discount_text = discount_badge.get_text()
                            discount_match = re.search(r'(\d+)%', discount_text)
                            if discount_match:
                                discount_percent = float(discount_match.group(1))
                                # Calculate original price from discount if not found
                                if not original_price and discount_percent > 0:
                                    original_price = price / (1 - discount_percent / 100)
                        
                        # Extract URL
                        link_elem = title_link or product.find('a', href=True)
                        if not link_elem:
                            continue
                        
                        relative_url = link_elem.get('href', '')
                        # Clean up URL (remove tracking parameters)
                        if '?' in relative_url:
                            relative_url = relative_url.split('?')[0]
                        url = f"https://www.amazon.in{relative_url}" if relative_url.startswith('/') else relative_url
                        
                        # Extract image
                        img_elem = (product.find('img', class_='s-image') or
                                   product.find('img', {'data-image-latency': True}) or
                                   product.find('img'))
                        image_url = img_elem.get('src', '') or img_elem.get('data-src', '') if img_elem else ''
                        
                        # Include items if:
                        # 1. Has original price > current price, OR
                        # 2. Has discount percentage > 0, OR
                        # 3. Include all products for debugging (we'll filter in UI if needed)
                        include_product = False
                        if (original_price and original_price > price) or discount_percent > 0:
                            include_product = True
                        else:
                            # For debugging: include all products to see what we're getting
                            # In production, you might want to remove this
                            include_product = True
                            logger.debug(f"Product without discount: {title[:50]} - ₹{price}")
                        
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
                            logger.debug(f"Added deal: {title[:50]} - ₹{price} (Original: ₹{original_price if original_price else 'N/A'})")
                    
                    except Exception as e:
                        logger.warning(f"Error parsing Amazon product: {str(e)}", exc_info=True)
                        continue
            
            except Exception as e:
                logger.error(f"Error scraping Amazon for term '{term}': {str(e)}")
                continue
        
        logger.info(f"Amazon scraper found {len(deals)} deals for category {category}")
        return deals


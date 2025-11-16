from scrapers.amazon_scraper import AmazonScraper
from scrapers.flipkart_scraper import FlipkartScraper
from scrapers.myntra_scraper import MyntraScraper
from scrapers.ajio_scraper import AjioScraper
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

class ScraperManager:
    """Manages multiple scrapers and coordinates scraping"""
    
    def __init__(self):
        # Initialize all available scrapers for Indian e-commerce sites
        self.scrapers = [
            AmazonScraper(),    # Amazon India
            FlipkartScraper(),  # Flipkart
            MyntraScraper(),    # Myntra
            AjioScraper(),      # Ajio
        ]
        logger.info(f"Initialized {len(self.scrapers)} scrapers: {[s.name for s in self.scrapers]}")
    
    def scrape_all(self, category: str, search_terms: List[str]) -> List[Dict]:
        """Scrape deals from all available scrapers"""
        all_deals = []
        
        for scraper in self.scrapers:
            try:
                logger.info(f"Scraping with {scraper.name} for category {category}")
                deals = scraper.scrape(category, search_terms)
                all_deals.extend(deals)
                logger.info(f"{scraper.name} returned {len(deals)} deals")
            except Exception as e:
                logger.error(f"Error with {scraper.name}: {str(e)}")
                continue
        
        return all_deals
    
    def get_available_scrapers(self) -> List[str]:
        """Get list of available scraper names"""
        return [scraper.name for scraper in self.scrapers]


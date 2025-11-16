"""
Selenium-based scraper for JavaScript-rendered websites
Requires: pip install selenium webdriver-manager
"""
from bs4 import BeautifulSoup
import logging
import time

logger = logging.getLogger(__name__)

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from webdriver_manager.chrome import ChromeDriverManager
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False
    logger.warning("Selenium not installed. Install with: pip install selenium webdriver-manager")


class SeleniumHelper:
    """Helper class for Selenium-based page fetching (not a scraper itself)"""
    
    def __init__(self, name: str):
        self.name = name
        self.driver = None
        self._init_driver()
    
    def _init_driver(self):
        """Initialize Selenium WebDriver"""
        if not SELENIUM_AVAILABLE:
            logger.warning("Selenium is not available. Scrapers will use BeautifulSoup (may not work for JS-rendered pages).")
            return
        
        try:
            chrome_options = Options()
            chrome_options.add_argument('--headless')  # Run in background
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
            
            # Try to get ChromeDriver - handle network issues gracefully
            try:
                # Try using webdriver-manager to download driver
                service = Service(ChromeDriverManager().install())
            except Exception as download_error:
                logger.warning(f"Could not download ChromeDriver automatically: {str(download_error)}")
                logger.info("Attempting to use system ChromeDriver (if available)...")
                try:
                    # Try using system ChromeDriver (if installed)
                    service = Service()  # Uses system PATH
                except Exception:
                    logger.warning("Selenium will not be available. Scrapers will use BeautifulSoup only.")
                    logger.info("To use Selenium: Install ChromeDriver manually or check internet connection")
                    self.driver = None
                    return
            
            try:
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
                logger.info(f"Selenium WebDriver initialized successfully for {self.name}")
            except Exception as driver_error:
                logger.warning(f"Could not start Chrome browser: {str(driver_error)}")
                logger.info("Make sure Chrome browser is installed. Scrapers will use BeautifulSoup only.")
                self.driver = None
                
        except Exception as e:
            logger.warning(f"Failed to initialize Selenium WebDriver: {str(e)}")
            logger.info("Scrapers will fall back to BeautifulSoup (requests library)")
            self.driver = None
    
    def _get_page_selenium(self, url: str, wait_time: int = 5) -> BeautifulSoup:
        """Fetch page using Selenium (handles JavaScript)"""
        if not self.driver:
            logger.debug("Selenium driver not available - should fall back to BeautifulSoup")
            return None
        
        try:
            logger.info(f"Fetching page with Selenium: {url[:80]}...")
            self.driver.get(url)
            
            # Wait for page to load and JavaScript to execute
            logger.debug(f"Waiting {wait_time} seconds for page to load...")
            time.sleep(wait_time)
            
            # Get page source after JavaScript execution
            page_source = self.driver.page_source
            logger.debug(f"Page loaded, HTML length: {len(page_source)} characters")
            
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Verify we got content
            title = soup.find('title')
            if title:
                logger.debug(f"Page title: {title.get_text(strip=True)[:100]}")
            
            return soup
        except Exception as e:
            logger.error(f"Error fetching page with Selenium: {str(e)}", exc_info=True)
            return None
    
    def close(self):
        """Close the WebDriver"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info(f"Selenium WebDriver closed for {self.name}")
            except Exception as e:
                logger.warning(f"Error closing WebDriver: {str(e)}")


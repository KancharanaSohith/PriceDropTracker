# 🛍️ Price Drop Tracker - India

A sophisticated web scraping system that finds the best deals and discounts across major Indian e-commerce websites. Select your preferred categories and get real-time deals with discount information in Indian Rupees (₹).

## Features

- 🎯 **Category-Based Scraping**: Select from multiple categories (Electronics, Fruits, Clothes, Sports, Electric items, etc.)
- 🔍 **Multi-Source Scraping**: Scrapes deals from 4 major Indian e-commerce platforms:
  - **Amazon India** (amazon.in)
  - **Flipkart** (flipkart.com)
  - **Myntra** (myntra.com)
  - **Ajio** (ajio.com)
- 💰 **Discount Tracking**: Shows original price, discounted price, and discount percentage in ₹ (INR)
- 🇮🇳 **India-Focused**: All prices in Indian Rupees, optimized for Indian market
- 🎨 **Modern UI**: Beautiful, responsive web interface built with HTML, CSS, and JavaScript
- ⚡ **Real-Time Results**: Get deals instantly with live scraping
- 🔄 **Smart Filtering**: Sort by discount, price, or name. Filter by source
- 🛡️ **Rate Limiting**: Built-in rate limiting to prevent overwhelming servers

## Technology Stack

- **Backend**: Python 3.8+
- **Web Framework**: Flask
- **Web Scraping**: BeautifulSoup4, Requests, Selenium (for JavaScript-rendered pages)
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Architecture**: Modular scraper system with base classes

## Installation

1. **Clone or navigate to the project directory**:
   ```bash
   cd PriceDropTracker
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Start the Flask server**:
   ```bash
   python app.py
   ```

2. **Open your web browser** and navigate to:
   ```
   http://localhost:5000
   ```

3. **Select categories** you're interested in (e.g., Electronics, Fruits, Clothes)

4. **Click "Find Deals"** to start scraping

5. **View results** with sorting and filtering options

## Project Structure

```
PriceDropTracker/
├── app.py                 # Flask application and API endpoints
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── scrapers/             # Scraper modules
│   ├── __init__.py
│   ├── base_scraper.py   # Base scraper class (required - all scrapers inherit from this)
│   ├── amazon_scraper.py # Amazon India scraper
│   ├── flipkart_scraper.py # Flipkart scraper
│   ├── myntra_scraper.py # Myntra scraper
│   ├── ajio_scraper.py   # Ajio scraper
│   └── scraper_manager.py # Manages all scrapers
├── utils/                # Utility modules
│   ├── __init__.py
│   ├── category_mapper.py # Maps categories to search terms
│   └── rate_limiter.py   # Rate limiting functionality
├── templates/            # HTML templates
│   └── index.html        # Main web interface
└── static/              # Static files
    ├── css/
    │   └── style.css    # Stylesheet
    └── js/
        └── app.js       # Frontend JavaScript
```

## Supported E-commerce Sites

1. **Amazon India** (amazon.in) - Electronics, home goods, and more
2. **Flipkart** (flipkart.com) - Wide range of products
3. **Myntra** (myntra.com) - Fashion and clothing
4. **Ajio** (ajio.com) - Fashion, lifestyle, and accessories

## Categories Available

- **Electronics**: Smartphones, laptops, tablets, headphones, etc.
- **Electric Items**: LED bulbs, extension cords, chargers, power banks, etc.
- **Fruits**: Fresh fruits and produce
- **Clothes**: T-shirts, jeans, dresses, jackets, etc.
- **Sports**: Sports equipment and accessories
- **Home & Kitchen**: Furniture, appliances, home decor
- **Books**: Fiction, non-fiction, textbooks
- **Toys & Games**: Action figures, board games, puzzles

**Note**: All prices are displayed in Indian Rupees (₹)

## Adding New Scrapers

To add a new scraper for a different website:

1. Create a new file in the `scrapers/` directory
2. Inherit from `BaseScraper` class
3. Implement the `scrape()` method
4. Add the scraper to `ScraperManager` in `scrapers/scraper_manager.py`

Example:
```python
from scrapers.base_scraper import BaseScraper

class MyNewScraper(BaseScraper):
    def __init__(self):
        super().__init__("My Store")
    
    def scrape(self, category: str, search_terms: List[str]) -> List[Dict]:
        # Your scraping logic here
        return deals
```

## Configuration

### Rate Limiting
Adjust rate limiting in `app.py`:
```python
rate_limiter = RateLimiter(max_requests=10, window_seconds=60)
```

### Adding Categories
Edit `utils/category_mapper.py` to add new categories and their search terms.

## Important Notes

⚠️ **Legal & Ethical Considerations**:
- Always respect websites' `robots.txt` files
- Don't scrape too aggressively (rate limiting is built-in)
- Some websites may block scrapers - use responsibly
- Check website terms of service before scraping

⚠️ **Current Implementation**:
- All 4 Indian e-commerce scrapers (Amazon India, Flipkart, Myntra, Ajio) are active by default
- The system uses public URLs (no login required) - base URLs are sufficient
- Prices are automatically converted and displayed in Indian Rupees (₹)
- The scrapers are optimized for Indian market with proper locale settings
- **Selenium support added** for JavaScript-rendered pages (requires Chrome browser)
- See `API_AND_SCRAPING_INFO.md` for detailed information about APIs and scraping challenges

## Troubleshooting

**Issue**: No deals found
- **Most common cause**: Sites use JavaScript to render content - install Selenium:
  ```bash
  pip install selenium webdriver-manager
  ```
- Make sure Chrome browser is installed (required for Selenium)
- Check your internet connection
- Some websites may block scrapers or show CAPTCHA
- Try different categories
- Check server logs for detailed error messages
- See `API_AND_SCRAPING_INFO.md` for more troubleshooting

**Issue**: Rate limit errors
- Wait a minute before making another request
- Adjust rate limiting settings if needed

**Issue**: Import errors
- Make sure all dependencies are installed: `pip install -r requirements.txt`
- Verify you're using Python 3.8 or higher

## Future Enhancements

- [ ] Add more e-commerce platforms
- [ ] Implement price history tracking
- [ ] Add email/SMS notifications for price drops
- [ ] Database storage for deals
- [ ] User accounts and saved searches
- [ ] API authentication
- [ ] Docker containerization

## License

This project is for educational purposes. Use responsibly and in accordance with website terms of service.

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

---

Built with ❤️ using Python, Flask, and Web Scraping


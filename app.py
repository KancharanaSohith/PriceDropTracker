from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import json
from datetime import datetime
from scrapers.scraper_manager import ScraperManager
from utils.category_mapper import CategoryMapper
from utils.rate_limiter import RateLimiter
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
# Suppress noisy Chrome/DevTools warnings
logging.getLogger('WDM').setLevel(logging.WARNING)
logging.getLogger('urllib3').setLevel(logging.WARNING)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Initialize components
scraper_manager = ScraperManager()
category_mapper = CategoryMapper()
rate_limiter = RateLimiter(max_requests=10, window_seconds=60)

@app.route('/')
def index():
    """Serve the main HTML page"""
    return render_template('index.html')

@app.route('/api/categories', methods=['GET'])
def get_categories():
    """Get available categories"""
    categories = category_mapper.get_all_categories()
    return jsonify({
        'success': True,
        'categories': categories
    })

@app.route('/api/scrape', methods=['POST'])
def scrape_deals():
    """Scrape deals based on selected categories"""
    try:
        # Rate limiting check
        if not rate_limiter.allow_request():
            return jsonify({
                'success': False,
                'error': 'Rate limit exceeded. Please wait before making another request.'
            }), 429

        data = request.get_json()
        categories = data.get('categories', [])
        
        if not categories:
            return jsonify({
                'success': False,
                'error': 'No categories selected'
            }), 400

        logger.info(f"Scraping deals for categories: {categories}")
        
        # Map categories to search terms
        search_terms = category_mapper.map_categories_to_terms(categories)
        
        # Scrape deals from all available scrapers
        all_deals = []
        for category, terms in search_terms.items():
            logger.info(f"Scraping {category} with terms: {terms}")
            deals = scraper_manager.scrape_all(category, terms)
            all_deals.extend(deals)
        
        # Sort by discount percentage (highest first)
        all_deals.sort(key=lambda x: x.get('discount_percent', 0), reverse=True)
        
        logger.info(f"Found {len(all_deals)} total deals")
        
        return jsonify({
            'success': True,
            'deals': all_deals,
            'count': len(all_deals),
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        logger.error(f"Error scraping deals: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)


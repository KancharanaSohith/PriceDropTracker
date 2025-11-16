from typing import List, Dict

class CategoryMapper:
    """Maps categories to search terms for web scraping"""
    
    def __init__(self):
        self.categories = {
            'electronics': {
                'display_name': 'Electronics',
                'search_terms': ['smartphone', 'laptop', 'tablet', 'headphones', 'smartwatch', 'camera']
            },
            'electric': {
                'display_name': 'Electric Items',
                'search_terms': ['led bulb', 'extension cord', 'usb charger', 'power bank', 'smart plug', 'cable']
            },
            'fruits': {
                'display_name': 'Fruits',
                'search_terms': ['apples', 'bananas', 'oranges', 'strawberries', 'grapes', 'mangoes']
            },
            'clothes': {
                'display_name': 'Clothes',
                'search_terms': ['t-shirt', 'jeans', 'shirt', 'dress', 'jacket', 'sweater']
            },
            'sports': {
                'display_name': 'Sports',
                'search_terms': ['basketball', 'football', 'yoga mat', 'dumbbells', 'running shoes', 'tennis racket']
            },
            'home': {
                'display_name': 'Home & Kitchen',
                'search_terms': ['furniture', 'kitchen appliances', 'home decor', 'bedding', 'cookware']
            },
            'books': {
                'display_name': 'Books',
                'search_terms': ['fiction', 'non-fiction', 'textbooks', 'novels', 'biography']
            },
            'toys': {
                'display_name': 'Toys & Games',
                'search_terms': ['action figures', 'board games', 'puzzles', 'educational toys', 'dolls']
            }
        }
    
    def get_all_categories(self) -> Dict[str, str]:
        """Get all available categories with display names"""
        return {
            key: value['display_name'] 
            for key, value in self.categories.items()
        }
    
    def map_categories_to_terms(self, categories: List[str]) -> Dict[str, List[str]]:
        """Map category names to their search terms"""
        result = {}
        
        for category in categories:
            category_lower = category.lower()
            if category_lower in self.categories:
                result[category] = self.categories[category_lower]['search_terms']
            else:
                # If category not found, use the category name itself as search term
                result[category] = [category]
        
        return result
    
    def get_category_info(self, category: str) -> Dict:
        """Get information about a specific category"""
        category_lower = category.lower()
        return self.categories.get(category_lower, {
            'display_name': category.title(),
            'search_terms': [category]
        })


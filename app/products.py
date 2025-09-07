"""
CUT Tuckshop Product Database
Food and beverage products available at Chinhoyi University of Technology tuckshop
"""

# CUT Tuckshop Product Database
PRODUCTS_DATABASE = {
    "main_meals": [
        {
            "id": 1,
            "name": "Sadza with Beef Stew",
            "brand": "CUT Tuckshop",
            "category": "main_meals",
            "subcategory": "sadza",
            "price": 3.50,
            "original_price": 4.00,
            "discount": 12,
            "availability": True,
            "stock_count": 25,
            "description": "Traditional sadza served with tender beef stew and vegetables. A hearty and filling meal perfect for lunch.",
            "features": ["Fresh sadza", "Tender beef", "Mixed vegetables", "Nutritious", "Filling"],
            "prep_time": "15-20 minutes",
            "spice_level": "mild",
            "vegetarian": False,
            "rating": 4.8,
            "reviews_count": 120,
            "keywords": ["sadza", "beef", "stew", "traditional", "lunch", "main", "meal", "filling"],
            "allergens": ["gluten"]
        },
        {
            "id": 2,
            "name": "Sadza with Chicken",
            "brand": "CUT Tuckshop",
            "category": "main_meals",
            "subcategory": "sadza",
            "price": 4.00,
            "original_price": 4.00,
            "discount": 0,
            "availability": True,
            "stock_count": 20,
            "description": "Fresh sadza with grilled chicken pieces and seasonal vegetables. Popular choice among students.",
            "features": ["Grilled chicken", "Fresh sadza", "Seasonal vegetables", "High protein"],
            "prep_time": "20-25 minutes",
            "spice_level": "mild",
            "vegetarian": False,
            "rating": 4.7,
            "reviews_count": 95,
            "keywords": ["sadza", "chicken", "grilled", "vegetables", "protein", "lunch", "dinner"],
            "allergens": ["gluten"]
        },
        {
            "id": 3,
            "name": "Rice and Beans",
            "brand": "CUT Tuckshop",
            "category": "main_meals",
            "subcategory": "rice",
            "price": 2.50,
            "original_price": 2.50,
            "discount": 0,
            "availability": True,
            "stock_count": 30,
            "description": "Nutritious rice and beans combo with tomato sauce. Great vegetarian option.",
            "features": ["High protein", "Vegetarian", "Filling", "Affordable"],
            "prep_time": "10-15 minutes",
            "spice_level": "mild",
            "vegetarian": True,
            "rating": 4.5,
            "reviews_count": 80,
            "keywords": ["rice", "beans", "vegetarian", "protein", "affordable", "healthy"],
            "allergens": []
        },
        {
            "id": 4,
            "name": "Fried Rice with Vegetables",
            "brand": "CUT Tuckshop",
            "category": "main_meals",
            "subcategory": "rice",
            "price": 3.00,
            "original_price": 3.00,
            "discount": 0,
            "availability": True,
            "stock_count": 15,
            "description": "Delicious fried rice with mixed vegetables and soy sauce. Quick and tasty meal.",
            "features": ["Mixed vegetables", "Flavorful", "Quick preparation", "Vegetarian"],
            "prep_time": "15-20 minutes",
            "spice_level": "mild",
            "vegetarian": True,
            "rating": 4.6,
            "reviews_count": 70,
            "keywords": ["fried rice", "vegetables", "vegetarian", "quick", "tasty"],
            "allergens": ["soy"]
        }
    ],
    "fast_food": [
        {
            "id": 5,
            "name": "Chips with Chicken",
            "brand": "CUT Tuckshop",
            "category": "fast_food",
            "subcategory": "chips",
            "price": 4.50,
            "original_price": 4.50,
            "discount": 0,
            "availability": True,
            "stock_count": 18,
            "description": "Crispy golden chips served with grilled chicken pieces. Perfect for a quick meal.",
            "features": ["Crispy chips", "Grilled chicken", "Quick service", "Popular choice"],
            "prep_time": "10-15 minutes",
            "spice_level": "mild",
            "vegetarian": False,
            "rating": 4.7,
            "reviews_count": 110,
            "keywords": ["chips", "chicken", "fast food", "crispy", "quick", "popular"],
            "allergens": []
        },
        {
            "id": 6,
            "name": "Plain Chips",
            "brand": "CUT Tuckshop",
            "category": "fast_food",
            "subcategory": "chips",
            "price": 2.00,
            "original_price": 2.00,
            "discount": 0,
            "availability": True,
            "stock_count": 35,
            "description": "Fresh golden chips, perfectly seasoned. Great as a snack or side dish.",
            "features": ["Crispy", "Fresh", "Affordable", "Quick"],
            "prep_time": "8-12 minutes",
            "spice_level": "none",
            "vegetarian": True,
            "rating": 4.4,
            "reviews_count": 85,
            "keywords": ["chips", "plain", "snack", "side", "crispy", "affordable"],
            "allergens": []
        },
        {
            "id": 7,
            "name": "Chips with Sausage",
            "brand": "CUT Tuckshop",
            "category": "fast_food",
            "subcategory": "chips",
            "price": 3.50,
            "original_price": 3.50,
            "discount": 0,
            "availability": True,
            "stock_count": 22,
            "description": "Crispy chips with grilled sausage. A student favorite for lunch or dinner.",
            "features": ["Grilled sausage", "Crispy chips", "Filling", "Affordable"],
            "prep_time": "12-15 minutes",
            "spice_level": "mild",
            "vegetarian": False,
            "rating": 4.6,
            "reviews_count": 90,
            "keywords": ["chips", "sausage", "student favorite", "filling", "lunch", "dinner"],
            "allergens": []
        }
    ],
    "beverages": [
        {
            "id": 8,
            "name": "Coca Cola",
            "brand": "Coca Cola",
            "category": "beverages",
            "subcategory": "soft_drinks",
            "price": 1.00,
            "original_price": 1.00,
            "discount": 0,
            "availability": True,
            "stock_count": 50,
            "description": "Classic Coca Cola. Perfect refreshment for any meal.",
            "features": ["Cold", "Refreshing", "Classic taste", "300ml"],
            "temperature": "cold",
            "size": "300ml",
            "caffeine": True,
            "vegetarian": True,
            "rating": 4.5,
            "reviews_count": 200,
            "keywords": ["coke", "cola", "soft drink", "cold", "refreshing", "classic"],
            "allergens": []
        },
        {
            "id": 9,
            "name": "Fanta Orange",
            "brand": "Coca Cola",
            "category": "beverages",
            "subcategory": "soft_drinks",
            "price": 1.00,
            "original_price": 1.00,
            "discount": 0,
            "availability": True,
            "stock_count": 45,
            "description": "Refreshing orange flavored soft drink. Great with any meal.",
            "features": ["Orange flavor", "Refreshing", "Cold", "300ml"],
            "temperature": "cold",
            "size": "300ml",
            "caffeine": False,
            "vegetarian": True,
            "rating": 4.4,
            "reviews_count": 150,
            "keywords": ["fanta", "orange", "soft drink", "cold", "refreshing", "flavor"],
            "allergens": []
        },
        {
            "id": 10,
            "name": "Sprite",
            "brand": "Coca Cola",
            "category": "beverages",
            "subcategory": "soft_drinks",
            "price": 1.00,
            "original_price": 1.00,
            "discount": 0,
            "availability": True,
            "stock_count": 40,
            "description": "Crisp lemon-lime flavored soda. Light and refreshing.",
            "features": ["Lemon-lime", "Crisp", "No caffeine", "300ml"],
            "temperature": "cold",
            "size": "300ml",
            "caffeine": False,
            "vegetarian": True,
            "rating": 4.3,
            "reviews_count": 130,
            "keywords": ["sprite", "lemon", "lime", "crisp", "refreshing", "no caffeine"],
            "allergens": []
        },
        {
            "id": 11,
            "name": "Fresh Orange Juice",
            "brand": "CUT Tuckshop",
            "category": "beverages",
            "subcategory": "juices",
            "price": 1.50,
            "original_price": 1.50,
            "discount": 0,
            "availability": True,
            "stock_count": 20,
            "description": "Freshly squeezed orange juice. Natural and healthy option.",
            "features": ["Fresh", "Natural", "Vitamin C", "No preservatives", "250ml"],
            "temperature": "cold",
            "size": "250ml",
            "caffeine": False,
            "vegetarian": True,
            "rating": 4.8,
            "reviews_count": 75,
            "keywords": ["orange juice", "fresh", "natural", "healthy", "vitamin c"],
            "allergens": []
        },
        {
            "id": 12,
            "name": "Bottled Water",
            "brand": "Pure Life",
            "category": "beverages",
            "subcategory": "water",
            "price": 0.50,
            "original_price": 0.50,
            "discount": 0,
            "availability": True,
            "stock_count": 100,
            "description": "Pure bottled water. Essential for staying hydrated.",
            "features": ["Pure", "Clean", "Refreshing", "500ml"],
            "temperature": "cold",
            "size": "500ml",
            "caffeine": False,
            "vegetarian": True,
            "rating": 4.2,
            "reviews_count": 50,
            "keywords": ["water", "bottled", "pure", "clean", "hydration"],
            "allergens": []
        },
        {
            "id": 13,
            "name": "Tea with Milk",
            "brand": "CUT Tuckshop",
            "category": "beverages",
            "subcategory": "hot_drinks",
            "price": 0.75,
            "original_price": 0.75,
            "discount": 0,
            "availability": True,
            "stock_count": 30,
            "description": "Hot tea with milk and sugar. Perfect for cold mornings.",
            "features": ["Hot", "Comforting", "With milk", "Energizing"],
            "temperature": "hot",
            "caffeine": True,
            "vegetarian": True,
            "rating": 4.6,
            "reviews_count": 85,
            "keywords": ["tea", "hot", "milk", "sugar", "comforting", "morning"],
            "allergens": ["dairy"]
        },
        {
            "id": 14,
            "name": "Coffee",
            "brand": "CUT Tuckshop",
            "category": "beverages",
            "subcategory": "hot_drinks",
            "price": 1.00,
            "original_price": 1.00,
            "discount": 0,
            "availability": True,
            "stock_count": 25,
            "description": "Fresh brewed coffee. Great for staying alert during studies.",
            "features": ["Fresh brewed", "Energizing", "Strong", "Hot"],
            "temperature": "hot",
            "caffeine": True,
            "vegetarian": True,
            "rating": 4.5,
            "reviews_count": 60,
            "keywords": ["coffee", "hot", "fresh", "energizing", "strong", "study"],
            "allergens": []
        }
    ],
    "snacks": [
        {
            "id": 15,
            "name": "Meat Pie",
            "brand": "CUT Tuckshop",
            "category": "snacks",
            "subcategory": "pastries",
            "price": 1.50,
            "original_price": 1.50,
            "discount": 0,
            "availability": True,
            "stock_count": 20,
            "description": "Homemade meat pie with seasoned beef filling. Perfect snack between classes.",
            "features": ["Homemade", "Beef filling", "Fresh", "Portable"],
            "prep_time": "Ready to serve",
            "vegetarian": False,
            "rating": 4.7,
            "reviews_count": 95,
            "keywords": ["meat pie", "beef", "homemade", "snack", "portable", "pastry"],
            "allergens": ["gluten", "eggs"]
        },
        {
            "id": 16,
            "name": "Chicken Pie",
            "brand": "CUT Tuckshop",
            "category": "snacks",
            "subcategory": "pastries",
            "price": 1.75,
            "original_price": 1.75,
            "discount": 0,
            "availability": True,
            "stock_count": 15,
            "description": "Delicious chicken pie with vegetables. Great for a quick meal.",
            "features": ["Chicken and vegetables", "Flaky pastry", "Filling", "Fresh"],
            "prep_time": "Ready to serve",
            "vegetarian": False,
            "rating": 4.6,
            "reviews_count": 70,
            "keywords": ["chicken pie", "vegetables", "pastry", "quick meal", "filling"],
            "allergens": ["gluten", "eggs"]
        },
        {
            "id": 17,
            "name": "Samosa",
            "brand": "CUT Tuckshop",
            "category": "snacks",
            "subcategory": "fried",
            "price": 0.75,
            "original_price": 0.75,
            "discount": 0,
            "availability": True,
            "stock_count": 40,
            "description": "Crispy samosa with spiced vegetable filling. Perfect tea-time snack.",
            "features": ["Crispy", "Spiced vegetables", "Affordable", "Popular"],
            "prep_time": "Ready to serve",
            "spice_level": "medium",
            "vegetarian": True,
            "rating": 4.4,
            "reviews_count": 120,
            "keywords": ["samosa", "crispy", "spiced", "vegetables", "tea time", "snack"],
            "allergens": ["gluten"]
        },
        {
            "id": 18,
            "name": "Mandazi",
            "brand": "CUT Tuckshop",
            "category": "snacks",
            "subcategory": "pastries",
            "price": 0.50,
            "original_price": 0.50,
            "discount": 0,
            "availability": True,
            "stock_count": 30,
            "description": "Traditional fried dough. Sweet and satisfying snack.",
            "features": ["Traditional", "Sweet", "Fried", "Affordable"],
            "prep_time": "Ready to serve",
            "vegetarian": True,
            "rating": 4.3,
            "reviews_count": 80,
            "keywords": ["mandazi", "traditional", "sweet", "fried", "dough", "snack"],
            "allergens": ["gluten", "eggs"]
        }
    ],
    "combo_meals": [
        {
            "id": 19,
            "name": "Student Special Combo",
            "brand": "CUT Tuckshop",
            "category": "combo_meals",
            "subcategory": "specials",
            "price": 5.00,
            "original_price": 6.00,
            "discount": 17,
            "availability": True,
            "stock_count": 12,
            "description": "Sadza with chicken, chips, and a drink. Perfect value meal for students.",
            "features": ["Complete meal", "Great value", "Popular", "Filling"],
            "prep_time": "20-25 minutes",
            "vegetarian": False,
            "rating": 4.9,
            "reviews_count": 150,
            "keywords": ["student special", "combo", "sadza", "chicken", "chips", "drink", "value"],
            "allergens": ["gluten"]
        },
        {
            "id": 20,
            "name": "Quick Lunch Combo",
            "brand": "CUT Tuckshop",
            "category": "combo_meals",
            "subcategory": "lunch",
            "price": 4.50,
            "original_price": 4.50,
            "discount": 0,
            "availability": True,
            "stock_count": 15,
            "description": "Rice and beans with a drink and samosa. Quick and nutritious.",
            "features": ["Quick service", "Nutritious", "Vegetarian", "Good value"],
            "prep_time": "10-15 minutes",
            "vegetarian": True,
            "rating": 4.5,
            "reviews_count": 90,
            "keywords": ["quick lunch", "combo", "rice", "beans", "drink", "samosa", "nutritious"],
            "allergens": ["gluten"]
        }
    ]
}

# Flatten all products into a single list for easier searching
def get_all_products():
    """Return all products as a flat list"""
    all_products = []
    for category, products in PRODUCTS_DATABASE.items():
        all_products.extend(products)
    return all_products

# Categories for easy browsing
CATEGORIES = {
    "main_meals": {
        "name": "Main Meals",
        "description": "Hearty meals including sadza, rice, and traditional dishes",
        "subcategories": ["sadza", "rice", "traditional"],
        "keywords": ["sadza", "rice", "main", "meal", "lunch", "dinner", "traditional"]
    },
    "fast_food": {
        "name": "Fast Food",
        "description": "Quick meals including chips and fried foods",
        "subcategories": ["chips", "fried", "quick"],
        "keywords": ["chips", "fast", "quick", "fried", "takeaway"]
    },
    "beverages": {
        "name": "Drinks & Beverages",
        "description": "Soft drinks, juices, water, tea, and coffee",
        "subcategories": ["soft_drinks", "juices", "water", "hot_drinks"],
        "keywords": ["drink", "beverage", "cold", "hot", "juice", "water", "tea", "coffee", "soda"]
    },
    "snacks": {
        "name": "Snacks & Pastries",
        "description": "Light snacks, pies, samosas, and pastries",
        "subcategories": ["pastries", "fried", "sweet"],
        "keywords": ["snack", "pie", "samosa", "pastry", "light", "quick"]
    },
    "combo_meals": {
        "name": "Combo Meals",
        "description": "Complete meal deals with great value",
        "subcategories": ["specials", "lunch", "dinner"],
        "keywords": ["combo", "special", "deal", "value", "complete", "meal"]
    }
}

# Brands available
BRANDS = {
    "CUT Tuckshop": {
        "name": "CUT Tuckshop",
        "description": "Fresh homemade food from Chinhoyi University of Technology tuckshop"
    },
    "Coca Cola": {
        "name": "Coca Cola",
        "description": "World's favorite soft drinks"
    },
    "Pure Life": {
        "name": "Pure Life",
        "description": "Pure and clean bottled water"
    }
}

def get_product_by_id(product_id):
    """Get a specific product by ID"""
    all_products = get_all_products()
    for product in all_products:
        if product["id"] == product_id:
            return product
    return None

def get_products_by_category(category):
    """Get all products in a specific category"""
    return PRODUCTS_DATABASE.get(category, [])

def get_products_by_brand(brand_name):
    """Get all products from a specific brand"""
    all_products = get_all_products()
    return [p for p in all_products if p["brand"].lower() == brand_name.lower()]

def search_products_by_keyword(keyword):
    """Search products by keyword in name, description, keywords, or category"""
    all_products = get_all_products()
    keyword = keyword.lower()
    results = []
    
    # Common category mappings
    category_mappings = {
        'drinks': 'beverages',
        'drink': 'beverages', 
        'beverage': 'beverages',
        'food': ['main_meals', 'fast_food'],
        'meal': ['main_meals', 'combo_meals'],
        'snack': 'snacks',
        'sweet': 'desserts'
    }
    
    # Check if keyword maps to a category
    search_categories = []
    if keyword in category_mappings:
        mapped = category_mappings[keyword]
        if isinstance(mapped, list):
            search_categories.extend(mapped)
        else:
            search_categories.append(mapped)
    
    for product in all_products:
        # Search in name, description, and keywords
        if (keyword in product["name"].lower() or 
            keyword in product["description"].lower() or
            keyword in [k.lower() for k in product["keywords"]] or
            product["category"] in search_categories or
            keyword in product["category"].lower()):
            results.append(product)
    
    return results

def get_categories():
    """Get all available categories"""
    return CATEGORIES

def get_brands():
    """Get all available brands"""
    return BRANDS

def get_products_by_price_range(min_price=0, max_price=float('inf')):
    """Get products within a price range"""
    all_products = get_all_products()
    return [p for p in all_products if min_price <= p["price"] <= max_price]

def get_vegetarian_products():
    """Get all vegetarian products"""
    all_products = get_all_products()
    return [p for p in all_products if p.get("vegetarian", False)]

def get_available_products():
    """Get all available (in stock) products"""
    all_products = get_all_products()
    return [p for p in all_products if p["availability"] and p["stock_count"] > 0]

def get_featured_products():
    """Get featured/popular products"""
    all_products = get_all_products()
    # Sort by rating and reviews
    featured = sorted(all_products, key=lambda x: (x["rating"], x["reviews_count"]), reverse=True)
    return featured[:6]  # Top 6 products

def get_on_sale_products():
    """Get products that are on sale (have discount)"""
    all_products = get_all_products()
    return [p for p in all_products if p["discount"] > 0]

def search_products(query):
    """Search products by keyword (wrapper for search_products_by_keyword)"""
    return search_products_by_keyword(query)

def get_popular_products():
    """Get popular products (for now, return featured products)"""
    return get_featured_products()

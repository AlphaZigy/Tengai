"""
NLP Engine for Tengai - CUT Tuckshop Chatbot
Enhanced natural language processing for food ordering and conversation
"""

import re
import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from app.products import get_all_products, search_products_by_keyword, get_products_by_category, get_products_by_brand

class NLPEngine:
    def __init__(self):
        # Download required NLTK data
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt', quiet=True)
        
        try:
            nltk.data.find('corpora/stopwords')
        except LookupError:
            nltk.download('stopwords', quiet=True)
        
        self.stop_words = set(stopwords.words('english'))
        
        # Enhanced intent patterns for food ordering
        self.intent_patterns = {
            "greeting": [
                r'\b(hi|hello|hey|good\s+(morning|afternoon|evening)|greetings|what\'s\s+up|howdy|hiya)\b',
                r'\b(how\s+are\s+you|how\s+do\s+you\s+do|nice\s+to\s+meet\s+you)\b',
                r'\b(start|begin|tengai)\b'
            ],
            "goodbye": [
                r'\b(bye|goodbye|see\s+you|farewell|catch\s+you\s+later|talk\s+later|have\s+a\s+good\s+day)\b',
                r'\b(thanks|thank\s+you|thx|cheers|appreciate\s+it)\s*(bye|goodbye)?\b',
                r'\b(exit|quit|leave|done|finished)\b'
            ],
            "search_product": [
                r'\b(show\s+me|find|search\s+for|look\s+for|i\s+want|i\s+need|give\s+me|display)\b.*\b(food|meal|sadza|rice|chips|drink|beverage|snack)\b',
                r'\b(what\s+(do\s+you\s+)?have|what\'s\s+available|menu|food\s+options|what\s+can\s+i\s+(get|order|buy))\b',
                r'\b(hungry|eat|food|meal|lunch|dinner|breakfast|snack)\b',
                r'\b(sadza|rice|chips|chicken|beef|tea|coffee|juice|water|pie|samosa|mandazi)\b',
                r'\b(main\s+meals?|fast\s+food|beverages?|drinks?|snacks?|combo\s+meals?)\b'
            ],
            "add_to_cart": [
                r'\b(add\s+to\s+cart|put\s+in\s+cart|i\'ll\s+take|order|buy|get\s+me|add)\b',
                r'\b(i\s+want\s+to\s+(order|buy|get|have))\b',
                r'\b(please\s+(add|give\s+me|order))\b',
                r'\b(can\s+i\s+(have|get|order))\b'
            ],
            "remove_from_cart": [
                r'\b(remove|delete|take\s+out|cancel)\b.*\b(from\s+cart|order)\b',
                r'\b(don\'t\s+want|changed\s+my\s+mind|remove\s+that)\b',
                r'\b(clear\s+cart|empty\s+cart|start\s+over)\b'
            ],
            "view_cart": [
                r'\b(view\s+cart|my\s+cart|cart|what\'s\s+in\s+my\s+cart|show\s+my\s+(cart|order))\b',
                r'\b(what\s+did\s+i\s+order|my\s+order|order\s+summary)\b'
            ],
            "checkout": [
                r'\b(checkout|pay|complete\s+order|proceed|finish\s+order|place\s+order)\b',
                r'\b(ready\s+to\s+(pay|checkout)|finish\s+up|done\s+ordering)\b'
            ],
            "product_info": [
                r'\b(tell\s+me\s+about|more\s+info|details\s+about|what\s+is|describe|ingredients)\b',
                r'\b(how\s+(big|much|spicy)|what\'s\s+in|allergens)\b'
            ],
            "price": [
                r'\b(how\s+much|price|cost|how\s+expensive|cheap|affordable)\b',
                r'\b(what\s+does\s+it\s+cost|how\s+much\s+is|price\s+of)\b'
            ],
            "availability": [
                r'\b(available|in\s+stock|do\s+you\s+have|is\s+there)\b',
                r'\b(can\s+i\s+get|still\s+available|out\s+of\s+stock)\b'
            ],
            "help": [
                r'\b(help|what\s+can\s+you\s+do|how\s+does\s+this\s+work|assist|support|commands)\b',
                r'\b(i\'m\s+(lost|confused)|don\'t\s+understand|need\s+help)\b'
            ],
            "filter": [
                r'\b(vegetarian|vegan|no\s+meat|plant\s+based)\b',
                r'\b(under|less\s+than|below|maximum|budget|cheap|affordable)\b.*\$?\d+',
                r'\b(spicy|mild|hot|not\s+spicy)\b',
                r'\b(quick|fast|ready|immediate)\b'
            ]
        }
        
        # Food-specific entity patterns
        self.entity_patterns = {
            "food_item": [
                r'\b(sadza|rice|chips|chicken|beef|sausage|beans|vegetables?|stew)\b',
                r'\b(tea|coffee|juice|water|coke|cola|fanta|sprite)\b',
                r'\b(pie|samosa|mandazi|pastry)\b',
                r'\b(combo|meal|special)\b'
            ],
            "quantity": [
                r'\b(\d+|one|two|three|four|five|six|seven|eight|nine|ten)\b',
                r'\b(single|double|triple|couple|few|several|many)\b'
            ],
            "price": [
                r'\$?(\d+(?:\.\d{2})?)',
                r'\b(dollar|buck)s?\b'
            ],
            "size": [
                r'\b(small|medium|large|extra\s+large|xl|regular)\b',
                r'\b(\d+ml|\d+oz|cup|glass|bottle)\b'
            ],
            "preference": [
                r'\b(vegetarian|vegan|no\s+meat|halal|spicy|mild|hot|cold)\b',
                r'\b(with|without|no|extra|add|include|exclude)\b'
            ],
            "time": [
                r'\b(now|asap|quick|fast|immediate|ready|lunch|dinner|breakfast)\b',
                r'\b(morning|afternoon|evening|today|tonight)\b'
            ]
        }
        
        # Initialize TF-IDF vectorizer for product search
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2)
        )
        
        # Precompute product vectors
        self._initialize_product_search()
    
    def _initialize_product_search(self):
        """Initialize product search with TF-IDF vectors"""
        all_products = get_all_products()
        
        # Create product search corpus
        self.product_corpus = []
        self.products_list = []
        
        for product in all_products:
            # Combine name, description, keywords, and features for search
            text_parts = [
                product['name'],
                product['description'],
                ' '.join(product.get('keywords', [])),
                ' '.join(product.get('features', [])),
                product['category'],
                product['subcategory'],
                product['brand']
            ]
            
            search_text = ' '.join(text_parts).lower()
            self.product_corpus.append(search_text)
            self.products_list.append(product)
        
        # Fit TF-IDF vectorizer
        if self.product_corpus:
            self.product_vectors = self.tfidf_vectorizer.fit_transform(self.product_corpus)
    
    def classify_intent(self, text):
        """Classify the intent of user input"""
        text = text.lower().strip()
        
        # Score each intent
        intent_scores = {}
        
        for intent, patterns in self.intent_patterns.items():
            score = 0
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    score += 1
            
            if score > 0:
                intent_scores[intent] = score
        
        # Return intent with highest score
        if intent_scores:
            return max(intent_scores.items(), key=lambda x: x[1])[0]
        
        # Fallback: if no clear intent, try to determine from keywords
        search_keywords = ['sadza', 'rice', 'chips', 'chicken', 'drink', 'food', 'meal', 'hungry', 'eat']
        if any(keyword in text for keyword in search_keywords):
            return "search_product"
        
        cart_keywords = ['cart', 'order', 'add', 'buy', 'take', 'want']
        if any(keyword in text for keyword in cart_keywords):
            return "add_to_cart"
        
        greeting_keywords = ['hi', 'hello', 'hey', 'morning', 'afternoon', 'evening']
        if any(keyword in text for keyword in greeting_keywords):
            return "greeting"
        
        return "unknown"
    
    def extract_entities(self, text):
        """Extract entities from user input"""
        text = text.lower()
        entities = {}
        
        for entity_type, patterns in self.entity_patterns.items():
            matches = []
            for pattern in patterns:
                found_matches = re.findall(pattern, text, re.IGNORECASE)
                matches.extend(found_matches)
            
            if matches:
                entities[entity_type] = matches
        
        return entities
    
    def search_products(self, query, entities=None, limit=10):
        """Search for products using TF-IDF similarity"""
        if not query:
            return []
        
        query = query.lower().strip()
        
        # Handle specific categories
        if any(word in query for word in ['main meal', 'sadza', 'rice']):
            category_products = get_products_by_category('main_meals')
            if category_products:
                return category_products[:limit]
        
        if any(word in query for word in ['chips', 'fast food']):
            category_products = get_products_by_category('fast_food')
            if category_products:
                return category_products[:limit]
        
        if any(word in query for word in ['drink', 'beverage', 'tea', 'coffee', 'juice', 'water', 'coke', 'fanta', 'sprite']):
            category_products = get_products_by_category('beverages')
            if category_products:
                return category_products[:limit]
        
        if any(word in query for word in ['snack', 'pie', 'samosa', 'mandazi']):
            category_products = get_products_by_category('snacks')
            if category_products:
                return category_products[:limit]
        
        if any(word in query for word in ['combo', 'special', 'deal']):
            category_products = get_products_by_category('combo_meals')
            if category_products:
                return category_products[:limit]
        
        # TF-IDF search
        try:
            query_vector = self.tfidf_vectorizer.transform([query])
            similarities = cosine_similarity(query_vector, self.product_vectors).flatten()
            
            # Get top similar products
            top_indices = similarities.argsort()[-limit:][::-1]
            results = []
            
            for idx in top_indices:
                similarity_score = similarities[idx]
                if similarity_score > 0.1:  # Minimum similarity threshold
                    results.append(self.products_list[idx])
            
            # If no good TF-IDF matches, fall back to keyword search
            if len(results) == 0:
                results = search_products_by_keyword(query)[:limit]
            
            # Apply filters from entities
            if entities and len(results) > 0:
                results = self._apply_entity_filters(results, entities)
            
            return results[:limit]
            
        except Exception as e:
            print(f"Search error: {e}")
            # Fallback to keyword search
            return search_products_by_keyword(query)[:limit]
    
    def _apply_entity_filters(self, products, entities):
        """Apply entity-based filters to products"""
        filtered_products = products[:]
        
        # Price filter
        if 'price' in entities:
            try:
                max_price = float(entities['price'][0])
                filtered_products = [p for p in filtered_products if p['price'] <= max_price]
            except (ValueError, IndexError):
                pass
        
        # Vegetarian filter
        if 'preference' in entities:
            preferences = [p.lower() for p in entities['preference']]
            if 'vegetarian' in preferences or 'vegan' in preferences or 'no meat' in ' '.join(preferences):
                filtered_products = [p for p in filtered_products if p.get('vegetarian', False)]
        
        return filtered_products
    
    def get_product_recommendations(self, product_id, limit=3):
        """Get product recommendations based on similarity"""
        try:
            # Find the product
            target_product = None
            target_idx = None
            
            for idx, product in enumerate(self.products_list):
                if product['id'] == product_id:
                    target_product = product
                    target_idx = idx
                    break
            
            if target_product is None:
                return []
            
            # Get similar products
            target_vector = self.product_vectors[target_idx]
            similarities = cosine_similarity(target_vector, self.product_vectors).flatten()
            
            # Get top similar products (excluding the target product)
            top_indices = similarities.argsort()[-limit-1:-1][::-1]
            recommendations = []
            
            for idx in top_indices:
                if idx != target_idx and similarities[idx] > 0.2:
                    recommendations.append(self.products_list[idx])
            
            return recommendations[:limit]
            
        except Exception as e:
            print(f"Recommendation error: {e}")
            # Fallback: return products from same category
            if target_product:
                same_category = get_products_by_category(target_product['category'])
                return [p for p in same_category if p['id'] != product_id][:limit]
            return []
    
    def extract_product_mentions(self, text):
        """Extract specific product mentions from text"""
        text = text.lower()
        mentioned_products = []
        
        # Look for specific product names
        for product in self.products_list:
            product_name = product['name'].lower()
            if product_name in text:
                mentioned_products.append(product)
        
        # Look for numbered references (e.g., "product 1", "item 2")
        number_pattern = r'\b(?:product|item|number|#)\s*(\d+)\b'
        matches = re.findall(number_pattern, text)
        
        for match in matches:
            try:
                product_id = int(match)
                for product in self.products_list:
                    if product['id'] == product_id:
                        mentioned_products.append(product)
                        break
            except ValueError:
                continue
        
        return mentioned_products
    
    def preprocess_text(self, text):
        """Preprocess text for better understanding"""
        # Convert to lowercase
        text = text.lower().strip()
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Handle common contractions
        contractions = {
            "i'm": "i am",
            "i'll": "i will",
            "i'd": "i would",
            "can't": "cannot",
            "won't": "will not",
            "don't": "do not",
            "what's": "what is",
            "that's": "that is",
            "it's": "it is"
        }
        
        for contraction, expansion in contractions.items():
            text = text.replace(contraction, expansion)
        
        return text

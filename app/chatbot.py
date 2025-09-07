"""
Tengai - Intelligent Shopping Assistant for CUT Tuckshop
Advanced chatbot with learning capabilities, user memory, and personalization
"""

import random
import re
import uuid
from datetime import datetime
from app.nlp_engine import NLPEngine
from app.cart import ShoppingCart
from app.products import get_product_by_id, get_categories, get_brands
from app.memory_system import UserMemorySystem
from app.learning_system import AdaptiveLearningSystem

class TengaiAssistant:
    def __init__(self):
        self.nlp = NLPEngine()
        self.cart = ShoppingCart()
        self.memory_system = UserMemorySystem()
        self.learning_system = AdaptiveLearningSystem(self.memory_system)
        
        # Conversation state
        self.conversation_history = []
        self.current_products = []
        self.last_search_query = ""
        self.waiting_for_confirmation = False
        self.pending_action = None
        self.context = {}
        
        # Session management
        self.active_sessions = {}  # user_id -> session_id
    
    def get_session_id(self, user_id):
        """Get or create session ID for user"""
        if user_id not in self.active_sessions:
            self.active_sessions[user_id] = str(uuid.uuid4())
        return self.active_sessions[user_id]
    
    def process_message(self, message, user_id=None):
        """Process user message with intelligent learning and personalization"""
        if not user_id:
            user_id = "anonymous"
        
        session_id = self.get_session_id(user_id)
        
        # Update conversation state in learning system
        conversation_state = self.learning_system.get_conversation_state(user_id, session_id)
        
        # Add to conversation history
        self.conversation_history.append({
            'user': message,
            'timestamp': datetime.now(),
            'user_id': user_id
        })
        
        # Extract intent and entities using NLP
        intent = self.nlp.classify_intent(message)
        entities = self.nlp.extract_entities(message)
        confidence = 0.8  # Default confidence for now
        
        # Create intent result structure for compatibility
        intent_result = {
            'intent': intent,
            'entities': entities,
            'confidence': confidence
        }
        
        # Choose response strategy using reinforcement learning
        response_strategy = self.learning_system.choose_response_strategy(
            user_id, session_id, intent, message
        )
        
        # Update conversation state
        self.learning_system.update_conversation_state(
            user_id, session_id, intent, self.current_products
        )
        
        # Store last action for Q-learning
        conversation_state['last_action'] = response_strategy
        
        # Process intent and generate base response
        response = self._handle_intent(intent, entities, message, user_id)
        
        # Enhance response with personalization and learning
        enhanced_response = self.learning_system.generate_personalized_response(
            user_id, session_id, response, intent, conversation_state
        )
        
        # Store interaction in memory system
        session_id = self.get_session_id(user_id)
        self.memory_system.store_conversation(user_id, session_id, message, intent, enhanced_response['text'])
        
        # Add response to conversation history
        self.conversation_history.append({
            'assistant': enhanced_response['text'],
            'timestamp': datetime.now(),
            'intent': intent,
            'confidence': confidence,
            'strategy': response_strategy
        })
        
        return enhanced_response
    
    def provide_feedback(self, user_id, message_index, satisfaction_score, corrected_intent=None):
        """Allow users to provide feedback on responses"""
        if message_index >= len(self.conversation_history):
            return {"error": "Invalid message index"}
        
        conversation_entry = self.conversation_history[message_index]
        original_message = self.conversation_history[message_index - 1]['user'] if message_index > 0 else ""
        
        session_id = self.get_session_id(user_id)
        predicted_intent = conversation_entry.get('intent')
        actual_intent = corrected_intent or predicted_intent
        
        # Learn from feedback
        self.learning_system.learn_from_feedback(
            user_id, session_id, original_message, predicted_intent, 
            actual_intent, satisfaction_score
        )
        
        return {
            "message": "Thank you for your feedback! I'll learn from this to serve you better.",
            "learning_stats": self.learning_system.get_learning_statistics()
        }
    
    def _handle_intent(self, intent, entities, message, user_id):
        """Handle different intents and generate appropriate responses"""
        
        # Handle confirmation states first
        if self.waiting_for_confirmation:
            return self._handle_confirmation(message, user_id)
        
        # Route to specific intent handlers
        if intent == "greeting":
            return self._handle_greeting(user_id)
        elif intent == "search_product":
            return self._handle_product_search(entities, message, user_id)
        elif intent == "add_to_cart" or "add" in message.lower() and "cart" in message.lower():
            return self._handle_cart_add(entities, message, user_id)
        elif intent == "view_cart" or any(phrase in message.lower() for phrase in ["view cart", "show cart", "my cart", "cart contents"]):
            return self._handle_cart_view(entities, message, user_id)
        elif intent == "checkout" or any(phrase in message.lower() for phrase in ["checkout", "place order", "buy now", "order now"]):
            return self._handle_checkout(entities, message, user_id)
        elif intent == "order_status" or any(phrase in message.lower() for phrase in ["order status", "track order", "my orders", "order tracking"]):
            return self._handle_order_status(entities, message, user_id)
        elif intent == "remove_from_cart":
            return self._handle_remove_from_cart(entities)
        elif intent == "get_recommendations":
            return self._handle_recommendations(user_id)
        elif intent == "help":
            return self._handle_help()
        elif intent == "farewell":
            return self._handle_farewell(user_id)
        else:
            return self._handle_unknown(message, user_id)
    
    def _handle_greeting(self, user_id):
        """Handle greeting with personalization"""
        from app.database import tengai_db
        
        # Get user - handle both session_id and user_id
        user = None
        if isinstance(user_id, str) and not user_id.isdigit():
            # user_id is actually a session_id (UUID string)
            user = tengai_db.get_user_by_session(user_id)
        else:
            # user_id is a numeric user ID
            try:
                user = tengai_db.get_user_by_id(int(user_id))
            except (ValueError, TypeError):
                # Fallback: try as session_id
                user = tengai_db.get_user_by_session(user_id)
        
        if not user:
            return {
                "text": "👋 Hello there! Welcome to **Tengai**, your intelligent CUT Tuckshop assistant!\n\n� Please log in or register to start ordering delicious food and drinks from our tuckshop. I'm here to make your experience amazing!",
                "suggestions": ["Login", "Register", "Tell me more about Tengai"]
            }
        
        user_name = user['name'].split()[0]
        
        greetings = [
            f"Hi {user_name}! Welcome back to **Tengai**! 🍕 Ready for some delicious tuckshop treats?",
            f"Hello {user_name}! Great to see you again! 🛒 What sounds good today?",
            f"Hey {user_name}! **Tengai** here, ready to help with your tuckshop cravings! 🥤",
            f"Welcome back, {user_name}! I'm excited to help you find something tasty! 🍿"
        ]
        
        # Get user preferences for personalization
        preferences = self.memory_system.get_user_preferences(user_id)
        patterns = self.memory_system.analyze_order_patterns(user_id)
        
        greeting = random.choice(greetings)
        
        # Add personalized touch for returning users
        if patterns.get('total_orders', 0) > 0:
            if patterns.get('favorite_items'):
                fav_item = list(patterns['favorite_items'].keys())[0]
                greeting += f"\n\n💡 I noticed you love **{fav_item}** - it's available and fresh today!"
            
            # Add time-based suggestions
            current_hour = datetime.now().hour
            if 12 <= current_hour <= 14:
                greeting += f"\n\n🍽️ Perfect timing for lunch! Our meal combos are popular right now."
            elif 15 <= current_hour <= 17:
                greeting += f"\n\n☕ Afternoon snack time? Our fresh pastries and drinks are ready!"
        else:
            greeting += f"\n\n🌟 Since this is your first time, let me know what you're in the mood for - meals, snacks, drinks, or maybe a combo?"
        
        return {
            "text": greeting,
            "suggestions": [
                "🔍 Search for snacks",
                "🍕 Show me meals",
                "🥤 What drinks do you have?",
                "💡 Give me recommendations"
            ]
        }
    
    def _handle_product_search(self, entities, message, user_id):
        """Handle product search with appetizing, conversational responses"""
        from app.products import search_products, get_popular_products
        from app.database import tengai_db
        import random
        
        # Extract search keywords
        keywords = self._extract_search_keywords(message)
        
        if not keywords:
            return {
                "text": "I'd be happy to help you find something delicious! What are you in the mood for today? 😊\n\nYou could try asking me about:\n• Fresh sadza with beef stew\n• Crispy chips with chicken\n• Refreshing cold drinks\n• Sweet snacks and pastries",
                "suggestions": ["Show me main meals", "What drinks do you have?", "I want something sweet", "What's popular today?"]
            }
        
        # Search for products
        all_results = []
        for keyword in keywords:
            results = search_products(keyword)
            all_results.extend(results)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_results = []
        for product in all_results:
            if product['id'] not in seen:
                seen.add(product['id'])
                unique_results.append(product)
        
        products = unique_results[:12]  # Limit to 12 products
        
        if not products:
            return {
                "text": f"Hmm, I don't see anything matching '{' '.join(keywords)}' on our menu right now. 🤔\n\nBut don't worry! Let me show you some other delicious options that might catch your fancy:",
                "suggestions": ["Show me everything", "What's popular?", "Surprise me!", "Main meals"],
                "products": get_popular_products()[:6]
            }
        
        # Get user info for personalization
        session_token = user_id  # Assuming user_id is actually session token
        user = tengai_db.get_user_by_session(session_token) if session_token else None
        user_name = user['name'].split()[0] if user else "friend"
        
        # Create appetizing response based on product type
        category = products[0]['category']
        product_count = len(products)
        
        appetizing_responses = {
            'beverages': [
                f"Perfect timing, {user_name}! 🥤 I've got {product_count} refreshing drinks that'll hit the spot:",
                f"Ah, looking to quench your thirst? 💧 Here are {product_count} delicious drinks I'd recommend:",
                f"Great choice, {user_name}! 🌟 I have {product_count} perfectly chilled beverages waiting for you:"
            ],
            'main_meals': [
                f"Now we're talking, {user_name}! 🍽️ I've got {product_count} hearty meals that'll satisfy your hunger:",
                f"Excellent choice! �‍🍳 Here are {product_count} delicious meals fresh from our kitchen:",
                f"Your taste buds are in for a treat! 😋 I have {product_count} mouthwatering dishes ready:"
            ],
            'snacks': [
                f"Perfect for a quick bite, {user_name}! 🥨 Here are {product_count} tasty snacks to choose from:",
                f"Great for munching! 😊 I've got {product_count} delightful snacks that'll hit the spot:",
                f"These look absolutely irresistible! 🤤 {product_count} crispy, tasty snacks coming right up:"
            ],
            'fast_food': [
                f"Quick and delicious - my favorite combo! 🍟 Here are {product_count} fast options that'll satisfy:",
                f"Perfect for when you're in a hurry, {user_name}! ⚡ {product_count} tasty quick bites:",
                f"Fast food done right! � I have {product_count} speedy and scrumptious options:"
            ]
        }
        
        # Select random appetizing response
        response_options = appetizing_responses.get(category, [
            f"Wonderful choice, {user_name}! ✨ I found {product_count} amazing options for you:",
            f"You have excellent taste! 👌 Here are {product_count} fantastic items I'd love to recommend:",
            f"These look absolutely delicious! 🤩 {product_count} perfect choices coming your way:"
        ])
        
        main_response = random.choice(response_options)
        
        # Add personalized touches based on user history
        if user and user['total_orders'] > 0:
            if user['total_orders'] > 5:
                main_response += f"\n\n*As one of our valued regulars, you know quality when you see it!* 🌟"
            else:
                main_response += f"\n\n*Great to see you back! Hope you enjoy these as much as your last order.* 😊"
        
        # Create suggestions based on what was found
        suggestions = []
        if category == 'beverages':
            suggestions = ["Add to cart", "Show me snacks to go with this", "What's the coldest drink?", "Any healthy options?"]
        elif category == 'main_meals':
            suggestions = ["Add to cart", "What drinks go well with this?", "Show me combo deals", "Any vegetarian options?"]
        elif category == 'snacks':
            suggestions = ["Add to cart", "Show me drinks", "What's the crispiest?", "Any sweet options?"]
        else:
            suggestions = ["Add to cart", "Show me similar items", "What's most popular?", "Any meal deals?"]
        
        return {
            "text": main_response,
            "products": products,
            "suggestions": suggestions,
            "intent": "product_search",
            "strategy": "personalized_recommendation" if user and user['total_orders'] > 0 else "general_search"
        }
    
    def _handle_cart_add(self, entities, message, user_id):
        """Handle adding items to cart"""
        from app.database import tengai_db
        from app.products import get_product_by_id
        import re
        
        # Debug logging
        print(f"🔍 DEBUG: Cart add - user_id={user_id}, type={type(user_id)}")
        
        # Get user - handle both session_id and user_id
        user = None
        if isinstance(user_id, str) and not user_id.isdigit():
            print(f"🔍 DEBUG: Trying get_user_by_session with session_id: {user_id}")
            # user_id is actually a session_id (UUID string)
            user = tengai_db.get_user_by_session(user_id)
        else:
            print(f"🔍 DEBUG: Trying get_user_by_id with user_id: {user_id}")
            # user_id is a numeric user ID
            try:
                user = tengai_db.get_user_by_id(int(user_id))
            except (ValueError, TypeError):
                print(f"🔍 DEBUG: Fallback - trying get_user_by_session")
                # Fallback: try as session_id
                user = tengai_db.get_user_by_session(user_id)
        
        print(f"🔍 DEBUG: Found user: {user}")
        
        if not user:
            return {
                "text": "Oops! I need you to be logged in to add items to your cart. 🔐\n\nPlease log in first so I can help you place your order!",
                "suggestions": ["Login", "Register", "Continue browsing"]
            }
        
        user_name = user['name'].split()[0]
        
        # Extract product info from message
        product_name = None
        quantity = 1
        
        # Look for quantity
        quantity_match = re.search(r'(\d+)\s*(?:x|of|pieces?)?', message.lower())
        if quantity_match:
            quantity = int(quantity_match.group(1))
        
        # Extract product name from entities or message
        if entities.get('product'):
            product_name = entities['product'][0]
        elif entities.get('food_item'):
            product_name = entities['food_item'][0]
        else:
            # Try to extract from message directly
            # Look for known product names in the message
            from app.products import get_all_products
            all_products = get_all_products()
            for product in all_products:
                if product['name'].lower() in message.lower():
                    product_name = product['name']
                    break
            
            # If still no product found, try to extract from recent context
            if not product_name and hasattr(self, 'current_products') and self.current_products:
                # If user says "add to cart" after seeing products, add the first one
                product_name = self.current_products[0]['name']
        
        if not product_name:
            return {
                "text": f"I'd love to help you add something to your cart, {user_name}! 🛒\n\nCould you tell me which item you'd like? You can say something like:\n• 'Add Coca Cola to cart'\n• 'I want 2 meat pies'\n• 'Put chips with chicken in my cart'",
                "suggestions": ["Show me drinks", "Show me meals", "What's popular?", "View cart"]
            }
        
        # Find the product
        from app.products import get_all_products
        all_products = get_all_products()
        product = None
        
        for p in all_products:
            if product_name.lower() in p['name'].lower() or p['name'].lower() in product_name.lower():
                product = p
                break
        
        if not product:
            return {
                "text": f"Hmm, I couldn't find '{product_name}' on our menu, {user_name}. 🤔\n\nLet me show you what we have available!",
                "suggestions": ["Show me everything", "Search for something else", "What's popular?"],
                "products": get_all_products()[:6]
            }
        
        try:
            # Add to cart
            tengai_db.add_to_cart(user['id'], product['id'], quantity)
            
            # Get updated cart count for better messaging
            cart_items = tengai_db.get_cart_items(user['id'])
            cart_count = len(cart_items)
            
            # Create enthusiastic response with user's name
            responses = [
                f"Perfect choice, {user_name}! 🎉",
                f"Excellent pick, {user_name}! ✨", 
                f"Great selection, {user_name}! 👌",
                f"Wonderful choice, {user_name}! 🌟"
            ]
            
            import random
            main_response = random.choice(responses)
            main_response += f" I've successfully added {quantity}x **{product['name']}** to your cart!"
            
            # Add price info
            total_price = product['price'] * quantity
            main_response += f"\n\n💰 **Price:** ${product['price']:.2f} each"
            if quantity > 1:
                main_response += f" (${total_price:.2f} total)"
            
            # Add cart summary
            main_response += f"\n🛒 **Cart Status:** {cart_count} item{'s' if cart_count != 1 else ''} in your cart"
            
            # Encourage checkout with personalized message
            if cart_count >= 2:
                main_response += f"\n\n🍽️ You're building a nice order, {user_name}! Ready to checkout and get your delicious meal delivered?"
            else:
                main_response += f"\n\n😊 Would you like to add more items, or shall I help you checkout, {user_name}?"
            
            return {
                "text": main_response,
                "suggestions": ["Checkout now", "Add more items", "View my cart", "Show me drinks", "Show me snacks"],
                "intent": "cart_add_success"
            }
            
        except Exception as e:
            return {
                "text": f"Oops! I had trouble adding that to your cart, {user_name}. 😅\n\nLet me try that again for you!",
                "suggestions": ["Try again", "View cart", "Contact support"]
            }
    
    def _handle_cart_view(self, entities, message, user_id):
        """Handle viewing cart contents"""
        from app.database import tengai_db
        from app.products import get_product_by_id
        
        # Get user - handle both session_id and user_id
        user = None
        if isinstance(user_id, str) and not user_id.isdigit():
            # user_id is actually a session_id (UUID string)
            user = tengai_db.get_user_by_session(user_id)
        else:
            # user_id is a numeric user ID
            try:
                user = tengai_db.get_user_by_id(int(user_id))
            except (ValueError, TypeError):
                # Fallback: try as session_id
                user = tengai_db.get_user_by_session(user_id)
        
        if not user:
            return {
                "text": "You'll need to log in first to view your cart! 🔐\n\nOnce you're logged in, I can show you all your delicious selections.",
                "suggestions": ["Login", "Register", "Continue browsing"]
            }
        
        user_name = user['name'].split()[0]
        
        try:
            # Get cart items
            cart_items = tengai_db.get_cart_items(user['id'])
            
            if not cart_items:
                return {
                    "text": f"Your cart is empty right now, {user_name}! 🛒\n\nReady to fill it up with some delicious treats? Let me know what sounds good!",
                    "suggestions": ["Show me meals", "Show me drinks", "What's popular?", "Surprise me!"]
                }
            
            # Build cart summary
            total_amount = 0
            cart_text = f"Here's what's in your cart, {user_name}: 🛒✨\n\n"
            
            for item in cart_items:
                product = get_product_by_id(item['product_id'])
                if product:
                    item_total = product['price'] * item['quantity']
                    total_amount += item_total
                    cart_text += f"• {item['quantity']}x {product['name']} - ${item_total:.2f}\n"
            
            cart_text += f"\n💰 **Total: ${total_amount:.2f}**"
            cart_text += f"\n🍽️ Items: {len(cart_items)}"
            
            if total_amount > 10:
                cart_text += "\n\n🎉 Looking good! Ready to place your order?"
            else:
                cart_text += "\n\n😊 Maybe add a drink or snack to complete your meal?"
            
            return {
                "text": cart_text,
                "suggestions": ["Checkout now", "Add more items", "Remove items", "Clear cart"],
                "intent": "cart_view"
            }
            
        except Exception as e:
            return {
                "text": f"Sorry {user_name}, I'm having trouble accessing your cart right now. 😅\n\nPlease try again in a moment!",
                "suggestions": ["Try again", "Continue shopping", "Contact support"]
            }
    
    def _handle_order_status(self, entities, message, user_id):
        """Handle order status and tracking"""
        from app.database import tengai_db
        import re
        
        # Get user - handle both session_id and user_id
        user = None
        if isinstance(user_id, str) and not user_id.isdigit():
            # user_id is actually a session_id (UUID string)
            user = tengai_db.get_user_by_session(user_id)
        else:
            # user_id is a numeric user ID
            try:
                user = tengai_db.get_user_by_id(int(user_id))
            except (ValueError, TypeError):
                # Fallback: try as session_id
                user = tengai_db.get_user_by_session(user_id)
        
        if not user:
            return {
                "text": "Please log in to check your order status! 🔐",
                "suggestions": ["Login", "Register"]
            }
        
        user_name = user['name'].split()[0]
        
        # Check if user mentioned a specific order number
        order_number_match = re.search(r'TNG\w+', message.upper())
        
        try:
            if order_number_match:
                # Get specific order
                order_number = order_number_match.group()
                # This would need implementation in database
                return {
                    "text": f"Let me check order {order_number} for you, {user_name}! 🔍\n\n(This feature is coming soon!)",
                    "suggestions": ["Show recent orders", "Place new order", "Contact support"]
                }
            else:
                # Get recent orders
                orders = tengai_db.get_user_orders(user['id'], 5)
                
                if not orders:
                    return {
                        "text": f"You haven't placed any orders yet, {user_name}! 🍽️\n\nReady to order something delicious?",
                        "suggestions": ["Show me meals", "Show me drinks", "What's popular?"]
                    }
                
                # Show recent orders
                orders_text = f"Here are your recent orders, {user_name}: 📋\n\n"
                
                for order in orders[:3]:  # Show last 3 orders
                    status_emoji = {
                        'pending': '⏳',
                        'confirmed': '✅',
                        'preparing': '👨‍🍳',
                        'ready': '🎉',
                        'completed': '✅',
                        'cancelled': '❌'
                    }.get(order['status'], '📋')
                    
                    orders_text += f"{status_emoji} **{order['order_number']}** - ${order['total_amount']:.2f}\n"
                    orders_text += f"   Status: {order['status'].title()}\n"
                    orders_text += f"   Date: {order['created_at'][:10]}\n\n"
                
                return {
                    "text": orders_text,
                    "suggestions": ["Track specific order", "Order again", "Place new order", "View order details"],
                    "intent": "order_status"
                }
                
        except Exception as e:
            return {
                "text": f"Sorry {user_name}, I'm having trouble checking your orders right now. 😅",
                "suggestions": ["Try again", "Contact support", "Place new order"]
            }

    def _handle_checkout(self, entities, message, user_id):
        """Handle checkout process"""
        from app.database import tengai_db
        from app.products import get_product_by_id
        import uuid
        
        # Get user - handle both session_id and user_id
        user = None
        if isinstance(user_id, str) and not user_id.isdigit():
            # user_id is actually a session_id (UUID string)
            user = tengai_db.get_user_by_session(user_id)
        else:
            # user_id is a numeric user ID
            try:
                user = tengai_db.get_user_by_id(int(user_id))
            except (ValueError, TypeError):
                # Fallback: try as session_id
                user = tengai_db.get_user_by_session(user_id)
        
        if not user:
            return {
                "text": "Please log in first to checkout! 🔐",
                "suggestions": ["Login", "Register"]
            }
        
        user_name = user['name'].split()[0]
        
        try:
            # Get cart items
            cart_items = tengai_db.get_cart_items(user['id'])
            
            if not cart_items:
                return {
                    "text": f"Your cart is empty, {user_name}! 🛒\n\nAdd some delicious items first, then I'll help you check out.",
                    "suggestions": ["Show me meals", "Show me drinks", "What's popular?"]
                }
            
            # Calculate total
            total_amount = 0
            order_items = []
            
            for item in cart_items:
                product = get_product_by_id(item['product_id'])
                if product:
                    item_total = product['price'] * item['quantity']
                    total_amount += item_total
                    order_items.append({
                        'product_id': item['product_id'],
                        'product_name': product['name'],
                        'quantity': item['quantity'],
                        'price': product['price'],
                        'total': item_total
                    })
            
            # Create order
            # Format cart_items for database method
            formatted_cart_items = []
            for item in order_items:
                formatted_cart_items.append({
                    'product_id': item['product_id'],
                    'product_name': item['product_name'],
                    'quantity': item['quantity'],
                    'unit_price': item['price'],
                    'total_price': item['total']
                })
            
            order_number = tengai_db.create_order(
                user_id=user['id'],
                cart_items=formatted_cart_items,
                total_amount=total_amount
            )
            
            if order_number:
                # Clear cart after successful order
                tengai_db.clear_cart(user['id'])
                
                # Calculate estimated delivery time (15-30 minutes based on items)
                estimated_minutes = min(15 + (len(order_items) * 3), 30)
                
                # Create personalized success message
                success_text = f"🎉 **Order confirmed, {user_name}!** Your delicious meal is on its way!\n\n"
                success_text += f"📋 **Order Number:** {order_number}\n"
                success_text += f"💰 **Total Amount:** ${total_amount:.2f}\n"
                success_text += f"🍽️ **Items Ordered:** {len(order_items)} item{'s' if len(order_items) != 1 else ''}\n\n"
                
                # Add item details
                success_text += "**Your Order:**\n"
                for item in order_items[:3]:  # Show first 3 items
                    success_text += f"• {item['quantity']}x {item['product_name']} - ${item['total']:.2f}\n"
                
                if len(order_items) > 3:
                    success_text += f"• ... and {len(order_items) - 3} more item{'s' if len(order_items) - 3 != 1 else ''}\n"
                
                success_text += f"\n⏰ **Estimated Delivery:** {estimated_minutes} minutes\n"
                success_text += f"🚀 Our kitchen team is already preparing your order!\n\n"
                success_text += f"📱 I'll keep you updated, {user_name}. You can ask me about your order status anytime!"
                
                return {
                    "text": success_text,
                    "suggestions": ["Track my order", "Order something else", "Rate my experience", "Contact support"],
                    "intent": "checkout_success",
                    "order_number": order_number,
                    "estimated_delivery": estimated_minutes
                }
            else:
                return {
                    "text": f"Sorry {user_name}, there was an issue processing your order. 😅\n\nPlease try again!",
                    "suggestions": ["Try again", "View cart", "Contact support"]
                }
                
        except Exception as e:
            print(f"🔍 DEBUG: Checkout error: {e}")
            print(f"🔍 DEBUG: Exception type: {type(e)}")
            import traceback
            traceback.print_exc()
            return {
                "text": f"Sorry {user_name}, I'm having trouble processing your checkout. 😅\n\nPlease try again in a moment!",
                "suggestions": ["Try again", "View cart", "Contact support"]
            }

    def _rank_products_by_preference(self, products, user_id):
        """Rank products based on user preferences and history"""
        preferences = self.memory_system.get_user_preferences(user_id)
        patterns = self.memory_system.analyze_order_patterns(user_id)
        
        # Create scoring system
        scored_products = []
        for product in products:
            score = 0
            
            # Boost score for previously ordered items
            if patterns.get('favorite_items', {}).get(product['name']):
                score += patterns['favorite_items'][product['name']] * 10
            
            # Boost score for preferred categories
            if 'category' in preferences:
                for pref in preferences['category']:
                    if pref['value'].lower() in product['category'].lower():
                        score += 5
            
            # Boost score for dietary preferences
            if 'dietary' in preferences:
                for pref in preferences['dietary']:
                    if pref['value'].lower() in product.get('tags', '').lower():
                        score += 3
            
            scored_products.append((product, score))
        
        # Sort by score (descending) and return products
        scored_products.sort(key=lambda x: x[1], reverse=True)
        return [product for product, score in scored_products]
    
    def _get_intelligent_suggestions(self, original_query, user_id):
        """Get intelligent product suggestions using learning system"""
        from app.products import get_popular_products
        
        # Get user patterns to suggest relevant alternatives
        patterns = self.memory_system.analyze_order_patterns(user_id)
        
        if patterns.get('favorite_categories'):
            # Suggest from user's favorite categories
            fav_category = list(patterns['favorite_categories'].keys())[0]
            from app.products import search_products
            suggestions = search_products(fav_category)
            if suggestions:
                return suggestions[:5]
        
        # Fall back to popular products
        return get_popular_products()[:5]
    
    def _handle_add_to_cart(self, entities, user_id):
        """Handle adding items to cart with smart quantity detection"""
        if not entities.get('product') and not self.current_products:
            return {
                "text": "🤔 I'm not sure what you'd like to add to your cart. Could you please specify the product?",
                "suggestions": [
                    "🔍 Search for products first",
                    "🛒 View current cart",
                    "💡 Get recommendations"
                ]
            }
        
        # Determine product to add
        if entities.get('product'):
            product_name = entities['product'][0]
            from app.products import search_products
            products = search_products(product_name)
            if not products:
                return {
                    "text": f"❌ Sorry, I couldn't find a product called **'{product_name}'**.",
                    "suggestions": ["🔍 Search for products", "💡 Get recommendations"]
                }
            product = products[0]
        elif self.current_products:
            # Add the first product from current search results
            product = self.current_products[0]
        else:
            return {
                "text": "🤔 I'm not sure which product you want to add. Please search for a product first.",
                "suggestions": ["🔍 Search for products", "💡 Get recommendations"]
            }
        
        # Determine quantity
        quantity = 1
        if entities.get('quantity'):
            try:
                quantity = int(entities['quantity'][0])
            except (ValueError, IndexError):
                quantity = 1
        
        # Add to cart
        success = self.cart.add_item(product['id'], quantity)
        
        if success:
            # Store preference for future recommendations
            self.memory_system.learn_user_preference(user_id, 'category', product['category'])
            
            total_items = self.cart.get_total_items()
            return {
                "text": f"✅ Added **{quantity}x {product['name']}** to your cart!\\n\\n🛒 Cart now has **{total_items}** items.",
                "suggestions": [
                    "🔍 Continue shopping",
                    "🛒 View cart",
                    "📦 Place order",
                    "❌ Remove from cart"
                ]
            }
        else:
            return {
                "text": f"❌ Sorry, couldn't add **{product['name']}** to cart. Please try again.",
                "suggestions": ["🛒 View cart", "🔍 Search for products"]
            }
    
    def _handle_view_cart(self):
        """Handle viewing cart contents"""
        items = self.cart.get_items()
        
        if not items:
            return {
                "text": "🛒 Your cart is empty. Start adding some delicious items!",
                "suggestions": [
                    "🔍 Search for products",
                    "🍕 Show me meals", 
                    "🥤 Show me drinks",
                    "💡 Get recommendations"
                ]
            }
        
        cart_text = "🛒 **Your Cart:**\\n\\n"
        total = 0
        
        for item in items:
            item_total = item['price'] * item['quantity']
            total += item_total
            cart_text += f"• **{item['quantity']}x {item['name']}** - R{item_total:.2f}\\n"
        
        cart_text += f"\\n💰 **Total: R{total:.2f}**"
        
        return {
            "text": cart_text,
            "suggestions": [
                "📦 Place order",
                "🔍 Continue shopping",
                "❌ Remove item",
                "🗑️ Clear cart"
            ]
        }
    
    def _handle_remove_from_cart(self, entities):
        """Handle removing items from cart"""
        if not entities.get('product'):
            items = self.cart.get_items()
            if not items:
                return {
                    "text": "🛒 Your cart is already empty!",
                    "suggestions": ["🔍 Search for products", "💡 Get recommendations"]
                }
            
            # Show items that can be removed
            item_list = "\\n".join([f"• {item['name']}" for item in items])
            return {
                "text": f"❌ Which item would you like to remove?\\n\\n{item_list}",
                "suggestions": [f"Remove {item['name']}" for item in items[:3]]
            }
        
        product_name = entities['product'][0]
        success = self.cart.remove_item_by_name(product_name)
        
        if success:
            return {
                "text": f"✅ Removed **{product_name}** from your cart.",
                "suggestions": ["🛒 View cart", "🔍 Continue shopping", "📦 Place order"]
            }
        else:
            return {
                "text": f"❌ Couldn't find **{product_name}** in your cart.",
                "suggestions": ["🛒 View cart", "🔍 Search for products"]
            }
    
    def _handle_place_order(self, user_id):
        """Handle order placement with confirmation"""
        items = self.cart.get_items()
        
        if not items:
            return {
                "text": "🛒 Your cart is empty! Add some items before placing an order.",
                "suggestions": ["🔍 Search for products", "💡 Get recommendations"]
            }
        
        total = sum(item['price'] * item['quantity'] for item in items)
        
        # Set confirmation state
        self.waiting_for_confirmation = True
        self.pending_action = "place_order"
        
        order_summary = "📦 **Order Summary:**\\n\\n"
        for item in items:
            item_total = item['price'] * item['quantity']
            order_summary += f"• **{item['quantity']}x {item['name']}** - R{item_total:.2f}\\n"
        
        order_summary += f"\\n💰 **Total: R{total:.2f}**"
        order_summary += "\\n\\n🏫 **Pickup Location:** CUT Tuckshop"
        order_summary += "\\n⏰ **Ready in:** 10-15 minutes"
        order_summary += "\\n\\n✅ Confirm your order?"
        
        return {
            "text": order_summary,
            "suggestions": ["✅ Yes, place order", "❌ Cancel", "🛒 Modify cart"]
        }
    
    def _handle_confirmation(self, message, user_id):
        """Handle order confirmation"""
        self.waiting_for_confirmation = False
        
        if self.pending_action == "place_order":
            # Check for confirmation
            confirmation_words = ['yes', 'confirm', 'place', 'order', 'ok', 'sure', '✅']
            cancel_words = ['no', 'cancel', 'stop', 'nevermind', '❌']
            
            message_lower = message.lower()
            
            if any(word in message_lower for word in confirmation_words):
                # Place the order
                items = self.cart.get_items()
                total = sum(item['price'] * item['quantity'] for item in items)
                
                # Store order in memory system
                for item in items:
                    product = get_product_by_id(item['id'])
                    if product:
                        self.memory_system.store_order(
                            user_id, self.get_session_id(user_id),
                            item['id'], item['name'], item['quantity'], 
                            item['price'], datetime.now()
                        )
                
                # Update user preferences based on order
                for item in items:
                    product = get_product_by_id(item['id'])
                    if product:
                        self.memory_system.learn_user_preference(user_id, 'category', product['category'])
                
                # Clear cart
                self.cart.clear()
                
                order_id = f"CUT{random.randint(1000, 9999)}"
                
                return {
                    "text": f"🎉 **Order Confirmed!**\\n\\n📋 **Order ID:** {order_id}\\n💰 **Total:** R{total:.2f}\\n🏫 **Pickup:** CUT Tuckshop\\n⏰ **Ready in:** 10-15 minutes\\n\\nThank you for using Tengai! 😊",
                    "suggestions": [
                        "🔍 Order again",
                        "💡 Get recommendations", 
                        "📱 Track order",
                        "⭐ Rate experience"
                    ]
                }
            
            elif any(word in message_lower for word in cancel_words):
                return {
                    "text": "❌ Order cancelled. Your items are still in your cart if you change your mind!",
                    "suggestions": ["🛒 View cart", "🔍 Continue shopping", "📦 Try ordering again"]
                }
        
        # Reset state and handle as normal message
        self.pending_action = None
        intent_result = self.nlp.extract_intent(message)
        return self._handle_intent(intent_result['intent'], intent_result['entities'], message, user_id)
    
    def _handle_recommendations(self, user_id):
        """Handle intelligent recommendations based on user data"""
        preferences = self.memory_system.get_user_preferences(user_id)
        patterns = self.memory_system.analyze_order_patterns(user_id)
        
        recommendations = []
        
        # Get recommendations based on order history
        if patterns.get('favorite_items'):
            # Recommend similar items to favorites
            fav_item = list(patterns['favorite_items'].keys())[0]
            from app.products import search_products
            similar_items = search_products(fav_item)
            recommendations.extend(similar_items[:3])
        
        # Get recommendations based on preferences
        if 'category' in preferences:
            fav_category = preferences['category'][0]['value']
            from app.products import search_products
            category_items = search_products(fav_category)
            recommendations.extend(category_items[:2])
        
        # Fall back to popular items
        if not recommendations:
            from app.products import get_popular_products
            recommendations = get_popular_products()[:5]
        
        # Remove duplicates while preserving order
        seen = set()
        unique_recommendations = []
        for item in recommendations:
            if item['name'] not in seen:
                seen.add(item['name'])
                unique_recommendations.append(item)
        
        self.current_products = unique_recommendations[:5]
        
        rec_text = "💡 **Personalized Recommendations:**\\n\\n"
        if patterns.get('total_orders', 0) > 0:
            rec_text += "Based on your order history:\\n\\n"
        else:
            rec_text += "Popular items you might like:\\n\\n"
        
        return {
            "text": rec_text.rstrip(),
            "products": unique_recommendations[:5],
            "suggestions": [
                f"Add {unique_recommendations[0]['name']}" if unique_recommendations else "Search products",
                "🔍 Search for something specific",
                "🛒 View cart",
                "📦 Place order"
            ]
        }
    
    def _handle_help(self):
        """Handle help requests"""
        return {
            "text": "🤖 **I'm Tengai, your CUT Tuckshop assistant!**\\n\\nHere's what I can help you with:\\n\\n🔍 **Search** for food, drinks, and snacks\\n🛒 **Add items** to your cart\\n💡 **Get recommendations** based on your preferences\\n📦 **Place orders** for tuckshop pickup\\n⭐ **Remember** your favorites for personalized service\\n\\n**Examples:**\\n• *'Show me burgers'*\\n• *'Add 2 Cokes to cart'*\\n• *'What do you recommend?'*\\n• *'Place my order'*",
            "suggestions": [
                "🔍 Search for products",
                "💡 Get recommendations",
                "🛒 View cart",
                "🍕 Show me meals"
            ]
        }
    
    def _handle_farewell(self, user_id):
        """Handle goodbye messages"""
        farewells = [
            "👋 Goodbye! Thanks for using Tengai - your CUT Tuckshop assistant!",
            "🌟 See you later! Hope you enjoyed your tuckshop experience!",
            "👋 Take care! Come back anytime for more delicious tuckshop treats!",
            "😊 Farewell! Tengai is always here when you need tuckshop help!"
        ]
        
        # Personalized farewell for frequent users
        patterns = self.memory_system.analyze_order_patterns(user_id)
        if patterns.get('total_orders', 0) > 5:
            farewells.append(f"👋 Thanks for being a loyal customer! You've made {patterns['total_orders']} orders with us!")
        
        return {
            "text": random.choice(farewells),
            "suggestions": []
        }
    
    def _handle_unknown(self, message, user_id):
        """Handle unknown intents with intelligent fallback"""
        
        # Try to extract any product names from the message
        from app.products import search_products
        potential_products = search_products(message)
        
        if potential_products:
            # Found products, treat as search
            self.current_products = potential_products[:5]
            return {
                "text": f"🤔 I think you might be looking for these products:",
                "products": potential_products[:5],
                "suggestions": [
                    f"Add {potential_products[0]['name']}" if potential_products else "Search products",
                    "💡 Get recommendations",
                    "🛒 View cart"
                ]
            }
        
        # No products found, provide helpful response
        unknown_responses = [
            "🤔 I'm not sure I understand. Could you rephrase that?",
            "❓ Sorry, I didn't quite get that. Can you tell me what you're looking for?",
            "🧐 Hmm, I'm not sure how to help with that. What would you like to do?",
        ]
        
        return {
            "text": random.choice(unknown_responses),
            "suggestions": [
                "🔍 Search for products",
                "💡 Get recommendations", 
                "🛒 View my cart",
                "❓ Get help"
            ]
        }
    
    def get_conversation_stats(self, user_id):
        """Get conversation and learning statistics"""
        patterns = self.memory_system.analyze_order_patterns(user_id)
        learning_stats = self.learning_system.get_learning_statistics()
        
        return {
            "user_stats": patterns,
            "learning_stats": learning_stats,
            "conversation_length": len(self.conversation_history)
        }
    
    def _extract_search_keywords(self, message):
        """Extract meaningful search keywords from user message"""
        import re
        
        # Convert to lowercase for processing
        text = message.lower()
        
        # Common food and drink categories to look for
        food_keywords = {
            'drinks': ['drinks', 'drink', 'beverage', 'beverages', 'juice', 'water', 'soda', 'coffee', 'tea', 'cold', 'refreshing', 'thirsty'],
            'food': ['food', 'meal', 'eat', 'hungry', 'lunch', 'dinner', 'breakfast'],
            'sadza': ['sadza', 'pap', 'maize'],
            'meat': ['beef', 'chicken', 'meat', 'stew', 'grilled'],
            'snacks': ['snacks', 'snack', 'chips', 'biscuits', 'sweets', 'candy', 'pie', 'samosa', 'mandazi'],
            'vegetables': ['vegetables', 'veggie', 'salad', 'greens', 'vegetarian'],
            'fast_food': ['burger', 'pizza', 'hot dog', 'fries'],
            'combo': ['combo', 'meal deal', 'special', 'value']
        }
        
        # Remove common stop words that don't help with search
        stop_words = ['do', 'you', 'have', 'show', 'me', 'get', 'find', 'want', 'need', 'looking', 'for', 'some', 'any', 'the', 'a', 'an', 'what', 'which', 'how', 'can', 'i', 'would', 'like', 'to', 'something', 'anything']
        
        # Check for specific drink-related patterns first
        drink_patterns = [
            r'\b(something|anything)\s+to\s+drink\b',
            r'\bto\s+drink\b',
            r'\bdrink\b',
            r'\bdrinks\b',
            r'\bbeverage\b',
            r'\bbeverages\b'
        ]
        
        for pattern in drink_patterns:
            if re.search(pattern, text):
                return ['drinks']
        
        # Extract words from the message
        words = re.findall(r'\b\w+\b', text)
        
        # Filter out stop words
        meaningful_words = [word for word in words if word not in stop_words and len(word) > 2]
        
        # Look for category matches
        for category, keywords in food_keywords.items():
            if any(keyword in text for keyword in keywords):
                return [category]
        
        # If no category match, return meaningful words
        return meaningful_words[:3]  # Limit to 3 most relevant words

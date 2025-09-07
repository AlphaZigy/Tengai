"""
Flask Web Application for Shopping Assistant Chatbot
Main web server that handles HTTP requests and serves the chatbot interface
"""

from flask import Flask, request, jsonify, render_template, session
import uuid
from datetime import datetime
import os
import sys

# Add the current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from app.chatbot import TengaiAssistant
from app.products import get_all_products, get_categories, get_brands, get_product_by_id
from app.auth import auth_bp
from app.database import tengai_db

# Initialize Flask app
app = Flask(__name__)
app.secret_key = 'shopping_assistant_secret_key_2024'

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/api/auth')

# Store chatbot instances per session
chatbot_sessions = {}

def get_chatbot(session_id):
    """Get or create chatbot instance for session"""
    if session_id not in chatbot_sessions:
        chatbot_sessions[session_id] = TengaiAssistant()
    return chatbot_sessions[session_id]

def get_current_user():
    """Get current logged-in user"""
    # First check if user_id is directly in session (after login)
    user_id = session.get('user_id')
    if user_id:
        return tengai_db.get_user_by_id(user_id)
    
    # Fallback: check by session token
    session_token = session.get('session_token')
    if session_token:
        return tengai_db.get_user_by_session(session_token)
    
    return None

@app.route('/')
def home():
    """Serve the main chat interface"""
    # Generate session ID if not exists
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
    
    return render_template('chat.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat messages"""
    try:
        data = request.get_json()
        message = data.get('message', '').strip()
        
        if not message:
            return jsonify({'error': 'No message provided'}), 400
        
        # Get session ID
        session_id = session.get('session_id', str(uuid.uuid4()))
        session['session_id'] = session_id
        
        # Get current user
        current_user = get_current_user()
        user_id = current_user['id'] if current_user else session_id
        
        # Get chatbot instance
        chatbot = get_chatbot(session_id)
        
        # Process message with correct user_id parameter
        response = chatbot.process_message(message, user_id)
        
        # Store chat history in database if user is logged in
        if current_user:
            try:
                tengai_db.store_chat_message(
                    user_id=current_user['id'],
                    session_id=session_id,
                    message=message,
                    response=response.get('text', ''),
                    intent=response.get('intent', 'unknown')
                )
            except Exception as e:
                app.logger.error(f"Error storing chat history: {str(e)}")
        
        # Add session info to response
        response['session_id'] = session_id
        response['timestamp'] = datetime.now().isoformat()
        response['user_logged_in'] = current_user is not None
        if current_user:
            response['user_name'] = current_user['name'].split()[0]
        
        return jsonify(response)
        
    except Exception as e:
        app.logger.error(f"Error in chat endpoint: {str(e)}")
        return jsonify({
            'error': 'Internal server error',
            'text': 'Sorry, I encountered an error. Please try again.',
            'type': 'error'
        }), 500

@app.route('/api/products', methods=['GET'])
def api_products():
    """Get all products"""
    try:
        products = get_all_products()
        return jsonify(products)
    except Exception as e:
        app.logger.error(f"Error in products endpoint: {str(e)}")
        return jsonify({'error': 'Failed to fetch products'}), 500

@app.route('/api/products/<int:product_id>', methods=['GET'])
def api_product_detail(product_id):
    """Get specific product details"""
    try:
        product = get_product_by_id(product_id)
        if product:
            return jsonify(product)
        else:
            return jsonify({'error': 'Product not found'}), 404
    except Exception as e:
        app.logger.error(f"Error in product detail endpoint: {str(e)}")
        return jsonify({'error': 'Failed to fetch product'}), 500

@app.route('/api/categories', methods=['GET'])
def api_categories():
    """Get all categories"""
    try:
        categories = get_categories()
        return jsonify(categories)
    except Exception as e:
        app.logger.error(f"Error in categories endpoint: {str(e)}")
        return jsonify({'error': 'Failed to fetch categories'}), 500

@app.route('/api/brands', methods=['GET'])
def api_brands():
    """Get all brands"""
    try:
        brands = get_brands()
        return jsonify(brands)
    except Exception as e:
        app.logger.error(f"Error in brands endpoint: {str(e)}")
        return jsonify({'error': 'Failed to fetch brands'}), 500

@app.route('/api/chat/history', methods=['GET'])
def get_chat_history():
    """Get chat history for current user"""
    try:
        current_user = get_current_user()
        if not current_user:
            return jsonify({'error': 'User not logged in'}), 401
        
        session_id = session.get('session_id')
        history = tengai_db.get_chat_history(current_user['id'], session_id)
        
        return jsonify({
            'history': history,
            'user_name': current_user['name']
        })
        
    except Exception as e:
        app.logger.error(f"Error getting chat history: {str(e)}")
        return jsonify({'error': 'Failed to get chat history'}), 500

@app.route('/api/user/status', methods=['GET'])
def user_status():
    """Get current user status"""
    try:
        current_user = get_current_user()
        session_debug = {
            'session_id': session.get('session_id'),
            'user_id': session.get('user_id'),
            'session_token': session.get('session_token'),
            'keys': list(session.keys())
        }
        
        if current_user:
            return jsonify({
                'logged_in': True,
                'user': {
                    'id': current_user['id'],
                    'name': current_user['name'],
                    'email': current_user['email']
                },
                'debug': session_debug
            })
        else:
            return jsonify({
                'logged_in': False,
                'debug': session_debug
            })
            
    except Exception as e:
        app.logger.error(f"Error getting user status: {str(e)}")
        return jsonify({'error': 'Failed to get user status'}), 500

@app.route('/api/cart', methods=['GET'])
def api_cart():
    """Get cart contents"""
    try:
        session_id = session.get('session_id')
        if not session_id:
            return jsonify({'error': 'No active session'}), 400
        
        chatbot = get_chatbot(session_id)
        cart_summary = chatbot.cart.get_summary()
        
        return jsonify(cart_summary)
    except Exception as e:
        app.logger.error(f"Error in cart endpoint: {str(e)}")
        return jsonify({'error': 'Failed to fetch cart'}), 500

@app.route('/api/cart/add', methods=['POST'])
def api_cart_add():
    """Add item to cart"""
    try:
        data = request.get_json()
        product_id = data.get('product_id')
        quantity = data.get('quantity', 1)
        size = data.get('size')
        color = data.get('color')
        
        if not product_id:
            return jsonify({'error': 'Product ID required'}), 400
        
        session_id = session.get('session_id')
        if not session_id:
            return jsonify({'error': 'No active session'}), 400
        
        chatbot = get_chatbot(session_id)
        success, message = chatbot.cart.add_item(product_id, quantity, size, color)
        
        if success:
            cart_summary = chatbot.cart.get_summary()
            return jsonify({
                'success': True,
                'message': message,
                'cart': cart_summary
            })
        else:
            return jsonify({
                'success': False,
                'message': message
            }), 400
            
    except Exception as e:
        app.logger.error(f"Error in cart add endpoint: {str(e)}")
        return jsonify({'error': 'Failed to add item to cart'}), 500

@app.route('/api/cart/remove', methods=['POST'])
def api_cart_remove():
    """Remove item from cart"""
    try:
        data = request.get_json()
        cart_item_id = data.get('cart_item_id')
        
        if not cart_item_id:
            return jsonify({'error': 'Cart item ID required'}), 400
        
        session_id = session.get('session_id')
        if not session_id:
            return jsonify({'error': 'No active session'}), 400
        
        chatbot = get_chatbot(session_id)
        success, message = chatbot.cart.remove_item(cart_item_id)
        
        if success:
            cart_summary = chatbot.cart.get_summary()
            return jsonify({
                'success': True,
                'message': message,
                'cart': cart_summary
            })
        else:
            return jsonify({
                'success': False,
                'message': message
            }), 400
            
    except Exception as e:
        app.logger.error(f"Error in cart remove endpoint: {str(e)}")
        return jsonify({'error': 'Failed to remove item from cart'}), 500

@app.route('/api/conversation/history', methods=['GET'])
def api_conversation_history():
    """Get conversation history"""
    try:
        session_id = session.get('session_id')
        if not session_id:
            return jsonify({'error': 'No active session'}), 400
        
        chatbot = get_chatbot(session_id)
        history = chatbot.get_conversation_history()
        
        # Convert datetime objects to strings
        formatted_history = []
        for item in history:
            formatted_item = item.copy()
            formatted_item['timestamp'] = item['timestamp'].isoformat()
            formatted_history.append(formatted_item)
        
        return jsonify(formatted_history)
    except Exception as e:
        app.logger.error(f"Error in conversation history endpoint: {str(e)}")
        return jsonify({'error': 'Failed to fetch conversation history'}), 500

@app.route('/api/conversation/reset', methods=['POST'])
def api_conversation_reset():
    """Reset conversation"""
    try:
        session_id = session.get('session_id')
        if not session_id:
            return jsonify({'error': 'No active session'}), 400
        
        chatbot = get_chatbot(session_id)
        chatbot.reset_conversation()
        
        return jsonify({'success': True, 'message': 'Conversation reset'})
    except Exception as e:
        app.logger.error(f"Error in conversation reset endpoint: {str(e)}")
        return jsonify({'error': 'Failed to reset conversation'}), 500

@app.route('/api/feedback', methods=['POST'])
def api_feedback():
    """Submit feedback on chatbot response"""
    try:
        data = request.get_json()
        session_id = session.get('session_id')
        user_id = session.get('user_id', 'anonymous')
        
        if not session_id:
            return jsonify({'error': 'No active session'}), 400
        
        chatbot = get_chatbot(session_id)
        
        # Extract feedback data
        message_index = data.get('message_index')
        satisfaction_score = data.get('satisfaction_score')  # 1-5 scale
        corrected_intent = data.get('corrected_intent')
        feedback_text = data.get('feedback_text', '')
        
        if message_index is None or satisfaction_score is None:
            return jsonify({'error': 'Message index and satisfaction score required'}), 400
        
        # Submit feedback to learning system
        result = chatbot.provide_feedback(
            user_id, message_index, satisfaction_score, corrected_intent
        )
        
        # Trigger continuous learning update
        chatbot.learning_system.continuous_learning_update()
        
        return jsonify({
            'message': result['message'],
            'learning_stats': result['learning_stats']
        })
        
    except Exception as e:
        app.logger.error(f"Error in feedback endpoint: {str(e)}")
        return jsonify({'error': 'Failed to submit feedback'}), 500

@app.route('/api/learning/stats', methods=['GET'])
def api_learning_stats():
    """Get learning system statistics"""
    try:
        session_id = session.get('session_id')
        user_id = session.get('user_id', 'anonymous')
        
        if not session_id:
            return jsonify({'error': 'No active session'}), 400
        
        chatbot = get_chatbot(session_id)
        stats = chatbot.get_conversation_stats(user_id)
        
        return jsonify(stats)
        
    except Exception as e:
        app.logger.error(f"Error in learning stats endpoint: {str(e)}")
        return jsonify({'error': 'Failed to fetch learning stats'}), 500

@app.route('/api/user/preferences', methods=['GET', 'POST'])
def api_user_preferences():
    """Get or update user preferences"""
    try:
        session_id = session.get('session_id')
        user_id = session.get('user_id', 'anonymous')
        
        if not session_id:
            return jsonify({'error': 'No active session'}), 400
        
        chatbot = get_chatbot(session_id)
        
        if request.method == 'GET':
            # Get current preferences
            preferences = chatbot.memory_system.get_user_preferences(user_id)
            return jsonify(preferences)
        
        elif request.method == 'POST':
            # Update preferences
            data = request.get_json()
            preference_type = data.get('type')  # 'category', 'dietary', etc.
            preference_value = data.get('value')
            
            if not preference_type or not preference_value:
                return jsonify({'error': 'Preference type and value required'}), 400
            
            chatbot.memory_system.update_user_preferences(user_id, preference_type, preference_value)
            
            return jsonify({
                'message': 'Preferences updated successfully',
                'updated_preferences': chatbot.memory_system.get_user_preferences(user_id)
            })
        
    except Exception as e:
        app.logger.error(f"Error in preferences endpoint: {str(e)}")
        return jsonify({'error': 'Failed to handle preferences'}), 500

@app.route('/api/user/history', methods=['GET'])
def api_user_history():
    """Get user order history and patterns"""
    try:
        session_id = session.get('session_id')
        user_id = session.get('user_id', 'anonymous')
        
        if not session_id:
            return jsonify({'error': 'No active session'}), 400
        
        chatbot = get_chatbot(session_id)
        patterns = chatbot.memory_system.analyze_order_patterns(user_id)
        
        return jsonify(patterns)
        
    except Exception as e:
        app.logger.error(f"Error in history endpoint: {str(e)}")
        return jsonify({'error': 'Failed to fetch user history'}), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    print("🍽️ Starting Tengai - CUT Tuckshop Assistant...")
    print("🌐 Open your browser and go to: http://localhost:5000")
    print("🛑 Press Ctrl+C to stop the server")
    print("=" * 60)
    
    # Enable debug mode for development
    app.run(debug=True, host='0.0.0.0', port=5000)

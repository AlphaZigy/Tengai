"""
Authentication and Cart Management Routes for Tengai
"""

from flask import Blueprint, request, jsonify, session, render_template
from app.database import tengai_db
from app.products import get_product_by_id, get_all_products
import secrets

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('auth/register.html')
    
    data = request.get_json()
    
    try:
        # Validate input
        email = data.get('email', '').strip().lower()
        name = data.get('name', '').strip()
        password = data.get('password', '')
        student_id = data.get('student_id', '').strip()
        phone = data.get('phone', '').strip()
        
        if not all([email, name, password]):
            return jsonify({'success': False, 'message': 'Email, name, and password are required'}), 400
        
        if len(password) < 6:
            return jsonify({'success': False, 'message': 'Password must be at least 6 characters'}), 400
        
        # Create user
        user_id = tengai_db.create_user(email, name, password, student_id, phone)
        
        # Create session
        session_token = tengai_db.create_session(user_id)
        
        # Set session
        session['user_id'] = user_id
        session['session_token'] = session_token
        
        return jsonify({
            'success': True, 
            'message': 'Account created successfully!',
            'user': {'id': user_id, 'name': name, 'email': email}
        })
        
    except ValueError as e:
        return jsonify({'success': False, 'message': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'message': 'Registration failed. Please try again.'}), 500

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('auth/login.html')
    
    data = request.get_json()
    
    try:
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        
        if not all([email, password]):
            return jsonify({'success': False, 'message': 'Email and password are required'}), 400
        
        # Authenticate user
        user = tengai_db.authenticate_user(email, password)
        
        if not user:
            return jsonify({'success': False, 'message': 'Invalid email or password'}), 401
        
        # Create session
        session_token = tengai_db.create_session(user['id'])
        
        # Set session data
        session['user_id'] = user['id']
        session['session_token'] = session_token
        
        # Update last login
        tengai_db.update_last_login(user['id'])
        
        return jsonify({
            'success': True,
            'message': f'Welcome back, {user["name"]}!',
            'user': {
                'id': user['id'],
                'name': user['name'],
                'email': user['email'],
                'total_orders': user['total_orders']
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': 'Login failed. Please try again.'}), 500

@auth_bp.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True, 'message': 'Logged out successfully'})

@auth_bp.route('/me', methods=['GET'])
def get_current_user():
    """Get current user info"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': 'Not authenticated'}), 401
    
    session_token = session.get('session_token')
    user = tengai_db.get_user_by_session(session_token)
    
    if not user:
        session.clear()
        return jsonify({'success': False, 'message': 'Session expired'}), 401
    
    return jsonify({
        'success': True,
        'user': {
            'id': user['id'],
            'name': user['name'],
            'email': user['email'],
            'total_orders': user['total_orders'],
            'total_spent': user['total_spent']
        }
    })

# Cart routes
@auth_bp.route('/cart/add', methods=['POST'])
def add_to_cart():
    """Add item to cart"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': 'Please login first'}), 401
    
    data = request.get_json()
    product_id = data.get('product_id')
    quantity = data.get('quantity', 1)
    
    if not product_id:
        return jsonify({'success': False, 'message': 'Product ID is required'}), 400
    
    # Verify product exists
    product = get_product_by_id(product_id)
    if not product:
        return jsonify({'success': False, 'message': 'Product not found'}), 404
    
    try:
        # Get user details
        user = tengai_db.get_user_by_id(user_id)
        user_name = user['name'].split()[0] if user else 'there'
        
        tengai_db.add_to_cart(user_id, product_id, quantity)
        
        # Get updated cart for better messaging
        cart_items = tengai_db.get_cart_items(user_id)
        cart_count = len(cart_items)
        
        message = f"Perfect choice, {user_name}! 🎉 {quantity}x {product['name']} added to your cart!"
        if cart_count >= 2:
            message += f" You now have {cart_count} items. Ready to checkout?"
        
        return jsonify({
            'success': True,
            'message': message,
            'product': product
        })
    except Exception as e:
        return jsonify({'success': False, 'message': 'Failed to add to cart'}), 500

@auth_bp.route('/cart', methods=['GET'])
def get_cart():
    """Get cart items"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': 'Please login first'}), 401
    
    try:
        cart_items = tengai_db.get_cart_items(user_id)
        
        # Enrich with product details
        enriched_items = []
        total_amount = 0
        
        for item in cart_items:
            product = get_product_by_id(item['product_id'])
            if product:
                item_total = product['price'] * item['quantity']
                enriched_items.append({
                    'id': item['id'],
                    'product_id': product['id'],
                    'product_name': product['name'],
                    'unit_price': product['price'],
                    'quantity': item['quantity'],
                    'total_price': item_total,
                    'product': product
                })
                total_amount += item_total
        
        return jsonify({
            'success': True,
            'cart_items': enriched_items,
            'total_amount': total_amount,
            'item_count': len(enriched_items)
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': 'Failed to get cart'}), 500

@auth_bp.route('/cart/checkout', methods=['POST'])
def checkout():
    """Checkout cart and create order"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': 'Please login first'}), 401
    
    data = request.get_json()
    payment_method = data.get('payment_method', 'cash')
    
    try:
        # Get cart items
        cart_items = tengai_db.get_cart_items(user_id)
        
        if not cart_items:
            return jsonify({'success': False, 'message': 'Cart is empty'}), 400
        
        # Calculate total and prepare items
        enriched_items = []
        total_amount = 0
        
        for item in cart_items:
            product = get_product_by_id(item['product_id'])
            if product:
                item_total = product['price'] * item['quantity']
                enriched_items.append({
                    'product_id': product['id'],
                    'product_name': product['name'],
                    'unit_price': product['price'],
                    'quantity': item['quantity'],
                    'total_price': item_total
                })
                total_amount += item_total
        
        # Create order
        order_number = tengai_db.create_order(user_id, enriched_items, total_amount, payment_method)
        
        # Clear cart
        tengai_db.clear_cart(user_id)
        
        return jsonify({
            'success': True,
            'message': 'Order placed successfully!',
            'order_number': order_number,
            'total_amount': total_amount,
            'estimated_ready_time': '15 minutes'
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': 'Checkout failed'}), 500

@auth_bp.route('/orders', methods=['GET'])
def get_orders():
    """Get user's orders"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': 'Please login first'}), 401
    
    try:
        orders = tengai_db.get_user_orders(user_id)
        return jsonify({
            'success': True,
            'orders': orders
        })
    except Exception as e:
        return jsonify({'success': False, 'message': 'Failed to get orders'}), 500

"""
Enhanced Database Schema for Tengai CUT Tuckshop Assistant
Includes user authentication, cart, orders, and chat history
"""

import sqlite3
import hashlib
import secrets
from datetime import datetime, timedelta
import json

class TengaiDatabase:
    def __init__(self, db_path="tengai.db"):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """Get database connection with row factory for dict-like access"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """Initialize all database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                student_id TEXT,
                phone TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                is_active BOOLEAN DEFAULT 1,
                preferences TEXT DEFAULT '{}',
                total_orders INTEGER DEFAULT 0,
                total_spent REAL DEFAULT 0.0,
                UNIQUE(student_id) ON CONFLICT IGNORE
            )
        ''')
        
        # Sessions table for login management
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                session_token TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP NOT NULL,
                is_active BOOLEAN DEFAULT 1,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Chat history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                message TEXT NOT NULL,
                sender TEXT NOT NULL CHECK (sender IN ('user', 'bot')),
                intent TEXT,
                confidence REAL,
                products_shown TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                session_id TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Shopping cart table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS shopping_cart (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 1,
                added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id),
                UNIQUE(user_id, product_id)
            )
        ''')
        
        # Orders table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                order_number TEXT UNIQUE NOT NULL,
                status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'confirmed', 'preparing', 'ready', 'completed', 'cancelled')),
                total_amount REAL NOT NULL,
                payment_method TEXT,
                payment_status TEXT DEFAULT 'pending' CHECK (payment_status IN ('pending', 'paid', 'failed', 'refunded')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                estimated_ready_time TIMESTAMP,
                notes TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Order items table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                product_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                total_price REAL NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders (id)
            )
        ''')
        
        # User feedback table (enhanced)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                message_id INTEGER,
                satisfaction_score INTEGER CHECK (satisfaction_score BETWEEN 1 AND 5),
                feedback_text TEXT,
                category TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                resolved BOOLEAN DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def hash_password(self, password):
        """Hash password with salt"""
        salt = secrets.token_hex(32)
        password_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
        return password_hash.hex(), salt
    
    def verify_password(self, password, password_hash, salt):
        """Verify password against hash"""
        return hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000).hex() == password_hash
    
    def create_user(self, email, name, password, student_id=None, phone=None):
        """Create new user account"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            password_hash, salt = self.hash_password(password)
            
            # Handle empty string student_id as None to avoid unique constraint issues
            if student_id == '':
                student_id = None
                
            cursor.execute('''
                INSERT INTO users (email, name, password_hash, salt, student_id, phone)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (email, name, password_hash, salt, student_id, phone))
            
            user_id = cursor.lastrowid
            conn.commit()
            return user_id
        except sqlite3.IntegrityError as e:
            if 'email' in str(e):
                raise ValueError("Email already exists")
            elif 'student_id' in str(e):
                raise ValueError("Student ID already exists")
            else:
                raise ValueError("User creation failed")
        finally:
            conn.close()

    def authenticate_user(self, email, password):
        """Authenticate user and return user data"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE email = ? AND is_active = 1', (email,))
        user = cursor.fetchone()
        
        if user and self.verify_password(password, user['password_hash'], user['salt']):
            # Update last login
            cursor.execute('UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?', (user['id'],))
            conn.commit()
            conn.close()
            return dict(user)
        
        conn.close()
        return None
    
    def create_session(self, user_id):
        """Create new session for user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        session_token = secrets.token_urlsafe(32)
        expires_at = datetime.now() + timedelta(days=30)  # 30 days
        
        cursor.execute('''
            INSERT INTO user_sessions (user_id, session_token, expires_at)
            VALUES (?, ?, ?)
        ''', (user_id, session_token, expires_at))
        
        conn.commit()
        conn.close()
        return session_token
    
    def get_user_by_session(self, session_token):
        """Get user by session token"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT u.* FROM users u
            JOIN user_sessions s ON u.id = s.user_id
            WHERE s.session_token = ? AND s.expires_at > CURRENT_TIMESTAMP AND s.is_active = 1
        ''', (session_token,))
        
        user = cursor.fetchone()
        conn.close()
        return dict(user) if user else None
    
    def get_user_by_id(self, user_id):
        """Get user by user ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM users WHERE id = ? AND is_active = 1
        ''', (user_id,))
        
        user = cursor.fetchone()
        conn.close()
        return dict(user) if user else None

    def update_last_login(self, user_id):
        """Update user's last login timestamp"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?
        ''', (user_id,))
        
        conn.commit()
        conn.close()

    def add_to_cart(self, user_id, product_id, quantity=1):
        """Add item to user's cart"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO shopping_cart (user_id, product_id, quantity, updated_at)
            VALUES (?, ?, 
                CASE WHEN EXISTS(SELECT 1 FROM shopping_cart WHERE user_id=? AND product_id=?) 
                THEN (SELECT quantity FROM shopping_cart WHERE user_id=? AND product_id=?) + ?
                ELSE ? END,
                CURRENT_TIMESTAMP)
        ''', (user_id, product_id, user_id, product_id, user_id, product_id, quantity, quantity))
        
        conn.commit()
        conn.close()
    
    def get_cart_items(self, user_id):
        """Get all items in user's cart"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM shopping_cart WHERE user_id = ? ORDER BY updated_at DESC
        ''', (user_id,))
        
        items = cursor.fetchall()
        conn.close()
        return [dict(item) for item in items]
    
    def clear_cart(self, user_id):
        """Clear user's cart"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM shopping_cart WHERE user_id = ?', (user_id,))
        conn.commit()
        conn.close()
    
    def create_order(self, user_id, cart_items, total_amount, payment_method="cash"):
        """Create order from cart items"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Generate order number
        order_number = f"TNG{datetime.now().strftime('%Y%m%d')}{secrets.token_hex(3).upper()}"
        
        # Create order
        cursor.execute('''
            INSERT INTO orders (user_id, order_number, total_amount, payment_method, estimated_ready_time)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, order_number, total_amount, payment_method, 
              datetime.now() + timedelta(minutes=15)))  # 15 min prep time
        
        order_id = cursor.lastrowid
        
        # Add order items
        for item in cart_items:
            cursor.execute('''
                INSERT INTO order_items (order_id, product_id, product_name, quantity, unit_price, total_price)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (order_id, item['product_id'], item['product_name'], 
                  item['quantity'], item['unit_price'], item['total_price']))
        
        # Update user stats
        cursor.execute('''
            UPDATE users SET total_orders = total_orders + 1, total_spent = total_spent + ?
            WHERE id = ?
        ''', (total_amount, user_id))
        
        conn.commit()
        conn.close()
        return order_number
    
    def get_user_orders(self, user_id, limit=10):
        """Get user's recent orders"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM orders WHERE user_id = ? 
            ORDER BY created_at DESC LIMIT ?
        ''', (user_id, limit))
        
        orders = cursor.fetchall()
        conn.close()
        return [dict(order) for order in orders]
    
    def save_chat_message(self, user_id, message, sender, intent=None, confidence=None, products_shown=None, session_id=None):
        """Save chat message to history"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO chat_history (user_id, message, sender, intent, confidence, products_shown, session_id)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, message, sender, intent, confidence, 
              json.dumps(products_shown) if products_shown else None, session_id))
        
        conn.commit()
        conn.close()
    
    def get_chat_history(self, user_id, limit=50):
        """Get user's chat history"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM chat_history WHERE user_id = ? 
            ORDER BY timestamp DESC LIMIT ?
        ''', (user_id, limit))
        
        messages = cursor.fetchall()
        conn.close()
        return [dict(msg) for msg in reversed(messages)]

# Initialize database
tengai_db = TengaiDatabase()

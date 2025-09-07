"""
User Preferences and Memory System for Tengai
Tracks user behavior, preferences, and learning patterns
"""

import json
import os
from datetime import datetime, timedelta
from collections import defaultdict, Counter
import sqlite3

class UserMemorySystem:
    def __init__(self, db_path="tengai_memory.db"):
        self.db_path = db_path
        self.init_database()
        
    def init_database(self):
        """Initialize SQLite database for user memory"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # User preferences table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_preferences (
                user_id TEXT,
                preference_type TEXT,
                preference_value TEXT,
                confidence REAL DEFAULT 1.0,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (user_id, preference_type, preference_value)
            )
        ''')
        
        # Conversation history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                session_id TEXT,
                message TEXT,
                intent TEXT,
                response TEXT,
                satisfaction_score REAL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Order history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS order_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                session_id TEXT,
                product_id INTEGER,
                product_name TEXT,
                quantity INTEGER,
                price REAL,
                order_time TEXT,
                pickup_time TEXT,
                rating INTEGER,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Learning feedback table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS learning_feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                intent_predicted TEXT,
                intent_actual TEXT,
                message TEXT,
                correction_type TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def learn_user_preference(self, user_id, preference_type, value, confidence=1.0):
        """Learn and store user preferences"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO user_preferences 
            (user_id, preference_type, preference_value, confidence, last_updated)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, preference_type, value, confidence, datetime.now()))
        
        conn.commit()
        conn.close()
    
    def get_user_preferences(self, user_id):
        """Get all preferences for a user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT preference_type, preference_value, confidence 
            FROM user_preferences 
            WHERE user_id = ? 
            ORDER BY confidence DESC, last_updated DESC
        ''', (user_id,))
        
        preferences = {}
        for pref_type, pref_value, confidence in cursor.fetchall():
            if pref_type not in preferences:
                preferences[pref_type] = []
            preferences[pref_type].append({
                'value': pref_value,
                'confidence': confidence
            })
        
        conn.close()
        return preferences
    
    def analyze_order_patterns(self, user_id):
        """Analyze user's ordering patterns"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get recent orders (last 30 days)
        thirty_days_ago = datetime.now() - timedelta(days=30)
        cursor.execute('''
            SELECT product_name, quantity, order_time, rating
            FROM order_history 
            WHERE user_id = ? AND timestamp > ?
            ORDER BY timestamp DESC
        ''', (user_id, thirty_days_ago))
        
        orders = cursor.fetchall()
        conn.close()
        
        if not orders:
            return {}
        
        # Analyze patterns
        product_frequency = Counter([order[0] for order in orders])
        avg_ratings = defaultdict(list)
        time_patterns = defaultdict(int)
        
        for product, quantity, order_time, rating in orders:
            if rating:
                avg_ratings[product].append(rating)
            
            # Analyze ordering times
            if order_time:
                try:
                    hour = datetime.fromisoformat(order_time).hour
                    if 6 <= hour < 12:
                        time_patterns['morning'] += 1
                    elif 12 <= hour < 17:
                        time_patterns['afternoon'] += 1
                    elif 17 <= hour < 21:
                        time_patterns['evening'] += 1
                except:
                    pass
        
        # Calculate average ratings
        for product in avg_ratings:
            avg_ratings[product] = sum(avg_ratings[product]) / len(avg_ratings[product])
        
        return {
            'favorite_items': dict(product_frequency.most_common(5)),
            'highly_rated_items': {k: v for k, v in avg_ratings.items() if v >= 4.0},
            'preferred_times': dict(time_patterns),
            'total_orders': len(orders)
        }
    
    def store_conversation(self, user_id, session_id, message, intent, response, satisfaction=None):
        """Store conversation for learning"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO conversations 
            (user_id, session_id, message, intent, response, satisfaction_score)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (user_id, session_id, message, intent, response, satisfaction))
        
        conn.commit()
        conn.close()
    
    def store_order(self, user_id, session_id, product_id, product_name, quantity, price, order_time):
        """Store order information"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO order_history 
            (user_id, session_id, product_id, product_name, quantity, price, order_time)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, session_id, product_id, product_name, quantity, price, order_time))
        
        conn.commit()
        conn.close()
    
    def provide_feedback(self, user_id, predicted_intent, actual_intent, message, correction_type):
        """Store feedback for intent correction"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO learning_feedback 
            (user_id, intent_predicted, intent_actual, message, correction_type)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, predicted_intent, actual_intent, message, correction_type))
        
        conn.commit()
        conn.close()
    
    def get_personalized_recommendations(self, user_id):
        """Generate personalized recommendations"""
        preferences = self.get_user_preferences(user_id)
        patterns = self.analyze_order_patterns(user_id)
        
        recommendations = {
            'suggested_items': [],
            'reasons': [],
            'time_based_suggestions': []
        }
        
        # Based on order history
        if 'favorite_items' in patterns:
            for item, count in list(patterns['favorite_items'].items())[:3]:
                recommendations['suggested_items'].append(item)
                recommendations['reasons'].append(f"You've ordered {item} {count} times")
        
        # Based on preferences
        if 'dietary' in preferences:
            dietary_prefs = [p['value'] for p in preferences['dietary']]
            if 'vegetarian' in dietary_prefs:
                recommendations['suggested_items'].extend(['Rice and Beans', 'Fried Rice with Vegetables'])
                recommendations['reasons'].append("Vegetarian options based on your preferences")
        
        # Time-based suggestions
        current_hour = datetime.now().hour
        if 11 <= current_hour <= 14:  # Lunch time
            recommendations['time_based_suggestions'] = [
                'Student Special Combo',
                'Sadza with Chicken',
                'Quick Lunch Combo'
            ]
        elif 15 <= current_hour <= 17:  # Afternoon snack
            recommendations['time_based_suggestions'] = [
                'Samosa',
                'Meat Pie',
                'Tea with Milk'
            ]
        
        return recommendations

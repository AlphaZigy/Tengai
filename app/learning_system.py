"""
Advanced Learning System for Tengai
Implements continuous learning, reinforcement learning, and adaptive intelligence
"""

import numpy as np
import json
import pickle
from datetime import datetime, timedelta
from collections import defaultdict, deque
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import SGDClassifier
from sklearn.metrics.pairwise import cosine_similarity
import random

class AdaptiveLearningSystem:
    def __init__(self, memory_system):
        self.memory_system = memory_system
        
        # Online learning models
        self.intent_classifier = SGDClassifier(loss='log_loss', learning_rate='adaptive', eta0=0.01)
        self.response_quality_predictor = SGDClassifier(loss='squared_error', learning_rate='adaptive')
        
        # Reinforcement learning components
        self.q_table = defaultdict(lambda: defaultdict(float))  # State-Action values
        self.learning_rate = 0.1
        self.discount_factor = 0.95
        self.exploration_rate = 0.1
        self.exploration_decay = 0.995
        
        # Conversation context and state tracking
        self.conversation_states = {}
        self.recent_feedback = deque(maxlen=1000)
        
        # Dynamic intent patterns (learned from user interactions)
        self.dynamic_patterns = defaultdict(list)
        self.pattern_confidence = defaultdict(float)
        
        # Initialize or load existing models
        self.load_models()
        
    def load_models(self):
        """Load pre-trained models if they exist"""
        try:
            with open('tengai_models.pkl', 'rb') as f:
                models = pickle.load(f)
                self.q_table = models.get('q_table', defaultdict(lambda: defaultdict(float)))
                self.dynamic_patterns = models.get('dynamic_patterns', defaultdict(list))
                self.pattern_confidence = models.get('pattern_confidence', defaultdict(float))
                print("✅ Loaded existing learning models")
        except FileNotFoundError:
            print("📚 Starting with fresh learning models")
    
    def save_models(self):
        """Save trained models"""
        models = {
            'q_table': dict(self.q_table),
            'dynamic_patterns': dict(self.dynamic_patterns),
            'pattern_confidence': dict(self.pattern_confidence),
            'timestamp': datetime.now().isoformat()
        }
        
        with open('tengai_models.pkl', 'wb') as f:
            pickle.dump(models, f)
    
    def get_conversation_state(self, user_id, session_id):
        """Get current conversation state"""
        key = f"{user_id}_{session_id}"
        
        if key not in self.conversation_states:
            # Initialize conversation state
            preferences = self.memory_system.get_user_preferences(user_id)
            patterns = self.memory_system.analyze_order_patterns(user_id)
            
            self.conversation_states[key] = {
                'user_preferences': preferences,
                'order_patterns': patterns,
                'conversation_turn': 0,
                'last_intent': None,
                'last_satisfaction': None,
                'current_products': [],
                'context_items': [],
                'session_start': datetime.now()
            }
        
        return self.conversation_states[key]
    
    def update_conversation_state(self, user_id, session_id, intent, products, satisfaction=None):
        """Update conversation state"""
        state = self.get_conversation_state(user_id, session_id)
        state['conversation_turn'] += 1
        state['last_intent'] = intent
        state['current_products'] = products
        if satisfaction is not None:
            state['last_satisfaction'] = satisfaction
    
    def choose_response_strategy(self, user_id, session_id, intent, message):
        """Use Q-learning to choose optimal response strategy"""
        state = self.get_conversation_state(user_id, session_id)
        
        # Define state features
        state_key = self.encode_state(state, intent, message)
        
        # Available actions (response strategies)
        actions = [
            'direct_answer',
            'ask_clarification', 
            'provide_alternatives',
            'personalized_recommendation',
            'explain_and_suggest'
        ]
        
        # Exploration vs Exploitation
        if random.random() < self.exploration_rate:
            # Explore: choose random action
            chosen_action = random.choice(actions)
        else:
            # Exploit: choose best action based on Q-values
            q_values = {action: self.q_table[state_key][action] for action in actions}
            chosen_action = max(q_values, key=q_values.get)
        
        return chosen_action
    
    def update_q_values(self, user_id, session_id, state_key, action, reward, next_state_key):
        """Update Q-values based on user feedback"""
        # Q-learning update rule
        current_q = self.q_table[state_key][action]
        
        # Get maximum Q-value for next state
        max_next_q = max(self.q_table[next_state_key].values()) if self.q_table[next_state_key] else 0
        
        # Update Q-value
        new_q = current_q + self.learning_rate * (reward + self.discount_factor * max_next_q - current_q)
        self.q_table[state_key][action] = new_q
        
        # Decay exploration rate
        self.exploration_rate *= self.exploration_decay
        self.exploration_rate = max(self.exploration_rate, 0.01)  # Minimum exploration
    
    def encode_state(self, conversation_state, intent, message):
        """Encode conversation state into a string key"""
        # Create a compact state representation
        features = [
            intent,
            str(conversation_state['conversation_turn']),
            'has_prefs' if conversation_state['user_preferences'] else 'no_prefs',
            'repeat_customer' if conversation_state['order_patterns'].get('total_orders', 0) > 0 else 'new_customer',
            'context' if conversation_state['current_products'] else 'no_context'
        ]
        
        return '_'.join(features)
    
    def learn_from_feedback(self, user_id, session_id, message, predicted_intent, actual_intent, satisfaction_score):
        """Learn from user feedback and corrections"""
        
        # Store feedback in memory system
        self.memory_system.provide_feedback(user_id, predicted_intent, actual_intent, message, 'user_correction')
        
        # Update dynamic patterns if intent was corrected
        if predicted_intent != actual_intent:
            # Learn new pattern for the actual intent
            self.dynamic_patterns[actual_intent].append(message.lower())
            self.pattern_confidence[actual_intent] += 0.1
            
            # Reduce confidence in incorrect pattern
            if predicted_intent in self.pattern_confidence:
                self.pattern_confidence[predicted_intent] -= 0.05
        
        # Update Q-values based on satisfaction
        state = self.get_conversation_state(user_id, session_id)
        state_key = self.encode_state(state, predicted_intent, message)
        
        # Convert satisfaction to reward (-1 to 1)
        reward = (satisfaction_score - 3) / 2  # Convert 1-5 scale to -1 to 1
        
        # Update Q-learning (assuming last action was taken)
        if state.get('last_action'):
            next_state_key = self.encode_state(state, actual_intent, message)
            self.update_q_values(user_id, session_id, state_key, state['last_action'], reward, next_state_key)
        
        # Store feedback for batch learning
        self.recent_feedback.append({
            'message': message,
            'predicted_intent': predicted_intent,
            'actual_intent': actual_intent,
            'satisfaction': satisfaction_score,
            'timestamp': datetime.now()
        })
    
    def get_improved_intent_patterns(self, intent):
        """Get dynamically learned patterns for an intent"""
        base_patterns = []  # Would come from base NLP engine
        learned_patterns = self.dynamic_patterns.get(intent, [])
        
        # Combine with confidence weighting
        all_patterns = base_patterns + learned_patterns
        return all_patterns
    
    def predict_user_satisfaction(self, user_id, intent, response_type, context):
        """Predict how satisfied user will be with a response"""
        # Features for satisfaction prediction
        features = [
            len(context.get('current_products', [])),
            1 if context.get('user_preferences') else 0,
            context.get('conversation_turn', 0),
            1 if intent in ['greeting', 'search_product'] else 0,
            1 if response_type == 'personalized_recommendation' else 0
        ]
        
        try:
            # Use trained model to predict satisfaction
            satisfaction_prediction = self.response_quality_predictor.predict([features])[0]
            return max(1, min(5, satisfaction_prediction))  # Clamp to 1-5 range
        except:
            return 3  # Default neutral satisfaction
    
    def generate_personalized_response(self, user_id, session_id, base_response, intent, context):
        """Enhance response with personalization"""
        preferences = context.get('user_preferences', {})
        patterns = context.get('order_patterns', {})
        
        # Add personalization based on learned preferences
        if intent == 'search_product' and patterns.get('favorite_items'):
            favorite = list(patterns['favorite_items'].keys())[0]
            base_response['text'] += f"\n\n💡 **Personal suggestion:** Based on your order history, you might also like **{favorite}** - you've ordered it {patterns['favorite_items'][favorite]} times!"
        
        # Add time-based suggestions
        current_hour = datetime.now().hour
        if intent == 'greeting' and 12 <= current_hour <= 14:
            if patterns.get('preferred_times', {}).get('afternoon', 0) > 3:
                base_response['text'] += f"\n\n⏰ I notice you often order during lunch time. Our lunch specials are ready!"
        
        # Add dietary preference awareness
        if 'dietary' in preferences:
            dietary_prefs = [p['value'] for p in preferences['dietary']]
            if 'vegetarian' in dietary_prefs and intent == 'search_product':
                base_response['suggestions'].append("Show me vegetarian options")
        
        return base_response
    
    def continuous_learning_update(self):
        """Perform batch learning updates periodically"""
        if len(self.recent_feedback) < 10:
            return
        
        # Analyze recent feedback patterns
        intent_accuracy = defaultdict(list)
        satisfaction_by_intent = defaultdict(list)
        
        for feedback in self.recent_feedback:
            correct = feedback['predicted_intent'] == feedback['actual_intent']
            intent_accuracy[feedback['predicted_intent']].append(correct)
            satisfaction_by_intent[feedback['actual_intent']].append(feedback['satisfaction'])
        
        # Update pattern confidence based on accuracy
        for intent, accuracies in intent_accuracy.items():
            accuracy = sum(accuracies) / len(accuracies)
            if accuracy < 0.7:  # Low accuracy threshold
                self.pattern_confidence[intent] *= 0.9  # Reduce confidence
            else:
                self.pattern_confidence[intent] = min(1.0, self.pattern_confidence[intent] * 1.1)
        
        # Save updated models
        self.save_models()
        
        print(f"🧠 Continuous learning update completed. Processed {len(self.recent_feedback)} feedback items.")
    
    def get_learning_statistics(self):
        """Get current learning system statistics"""
        return {
            'total_states_learned': len(self.q_table),
            'dynamic_patterns_count': sum(len(patterns) for patterns in self.dynamic_patterns.values()),
            'exploration_rate': self.exploration_rate,
            'recent_feedback_count': len(self.recent_feedback),
            'avg_pattern_confidence': np.mean(list(self.pattern_confidence.values())) if self.pattern_confidence else 0
        }

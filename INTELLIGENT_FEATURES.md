# 🧠 Tengai: Intelligent Learning Chatbot for CUT Tuckshop

## Overview

**Tengai** is an advanced AI-powered chatbot for the CUT Tuckshop that combines natural language processing, machine learning, and reinforcement learning to provide a personalized, continuously improving shopping experience.

## 🚀 Key Intelligence Features

### 1. **User Memory System**
- **Persistent Preferences**: Remembers your dietary preferences, favorite categories, and ordering patterns
- **Order History**: Tracks all previous orders to understand purchasing behavior
- **Personal Context**: Maintains conversation context across sessions
- **Smart Recommendations**: Suggests products based on your history and preferences

### 2. **Adaptive Learning System**
- **Reinforcement Learning**: Uses Q-learning to optimize response strategies
- **Continuous Learning**: Improves from user feedback and corrections
- **Dynamic Pattern Recognition**: Learns new conversation patterns from user interactions
- **Confidence Scoring**: Evaluates response quality and adjusts accordingly

### 3. **Advanced NLP Engine**
- **Intent Classification**: Understands complex user requests with high accuracy
- **Entity Extraction**: Identifies products, quantities, and preferences from natural language
- **Context Awareness**: Maintains conversation flow and context
- **Multilingual Support**: Ready for expansion to multiple languages

### 4. **Personalization Engine**
- **Smart Product Ranking**: Orders search results based on your preferences
- **Time-based Suggestions**: Adapts recommendations based on ordering times
- **Dietary Awareness**: Respects and promotes dietary preferences
- **Behavioral Analysis**: Identifies patterns in ordering behavior

## 🎯 How the Learning Works

### User Feedback Loop
1. **Conversation**: User interacts with Tengai
2. **Response Generation**: Tengai provides responses using learned strategies
3. **Feedback Collection**: Users rate responses (helpful/not helpful/improve)
4. **Learning Update**: System updates Q-values and patterns
5. **Improvement**: Future responses become more accurate and helpful

### Reinforcement Learning Process
- **State Representation**: Conversation context, user preferences, order history
- **Action Selection**: Choose from response strategies (direct answer, personalized recommendation, etc.)
- **Reward Function**: Based on user satisfaction scores (1-5 stars)
- **Q-Learning**: Updates action-value functions to optimize long-term satisfaction

### Continuous Learning Mechanisms
- **Online Learning**: Models update in real-time from user interactions
- **Pattern Discovery**: Identifies new conversation patterns automatically
- **Confidence Adaptation**: Adjusts confidence levels based on accuracy
- **Memory Consolidation**: Periodically saves learned patterns and Q-values

## 🛠 Technical Architecture

### Core Components

#### 1. **TengaiAssistant** (Main Chatbot Class)
```python
- User session management
- Conversation flow control
- Response generation and enhancement
- Feedback processing
```

#### 2. **AdaptiveLearningSystem**
```python
- Q-learning implementation
- Dynamic pattern learning
- Confidence scoring
- Feedback processing
```

#### 3. **UserMemorySystem**
```python
- SQLite database for persistence
- User preferences tracking
- Order history analysis
- Interaction logging
```

#### 4. **Enhanced NLP Engine**
```python
- Intent classification with confidence
- Entity extraction
- Context awareness
- Pattern matching
```

### Data Flow
```
User Input → NLP Processing → Intent Classification → 
Response Strategy Selection (RL) → Base Response Generation → 
Personalization → Response Delivery → Feedback Collection → 
Learning Update → Memory Storage
```

## 🎮 User Interface Features

### Smart Feedback System
- **Quick Feedback**: 👍 Helpful, 👎 Not Helpful buttons
- **Detailed Feedback**: Star rating system (1-5 stars)
- **Intent Correction**: Users can correct misunderstood intents
- **Learning Visualization**: Shows learning progress and stats

### Personalization Indicators
- **🎯 Recommended**: Products specifically recommended for you
- **⭐ Frequently Ordered**: Items you order often
- **🧠 Learning Badge**: Shows active learning status
- **Memory Indicator**: Displays learned preferences count

### Enhanced User Experience
- **Voice Input**: Speech-to-text for hands-free interaction
- **Smart Suggestions**: Context-aware suggestion buttons
- **Connection Monitoring**: Online/offline status indication
- **Accessibility**: Screen reader support and keyboard shortcuts

## 📊 Learning Analytics

### User Statistics
- Total orders placed
- Favorite items and categories
- Ordering patterns (time preferences)
- Dietary preferences
- Satisfaction trends

### System Learning Metrics
- Total Q-states learned
- Dynamic patterns discovered
- Average response confidence
- User satisfaction improvement over time
- Model accuracy trends

## 🔧 API Endpoints

### Core Chat API
- `POST /api/chat` - Send message and receive intelligent response
- `GET /api/learning/stats` - Get learning system statistics

### Feedback & Learning
- `POST /api/feedback` - Submit user feedback for learning
- `GET /api/user/preferences` - Get user preferences
- `POST /api/user/preferences` - Update user preferences
- `GET /api/user/history` - Get order history and patterns

### Product & Cart Management
- `GET /api/products` - Get all products
- `POST /api/cart/add` - Add items to cart
- `GET /api/cart` - View cart contents

## 🚀 Getting Started

### Installation
```bash
# Clone the repository
git clone <repository-url>
cd tengai

# Install dependencies
pip install -r requirements.txt

# Start the server
python app.py
```

### Usage
1. Open browser to `http://localhost:5000`
2. Start chatting with Tengai
3. Provide feedback to help Tengai learn
4. Enjoy personalized recommendations!

## 🔮 Future Enhancements

### Advanced AI Features
- **Deep Learning**: Neural networks for better intent understanding
- **Sentiment Analysis**: Emotion-aware responses
- **Predictive Ordering**: Anticipate user needs based on patterns
- **Multi-modal Input**: Image recognition for food items

### Learning Improvements
- **Federated Learning**: Learn from multiple users while preserving privacy
- **Meta-Learning**: Adapt to new users quickly
- **Explanation AI**: Explain why certain recommendations are made
- **Active Learning**: Ask strategic questions to improve understanding

### User Experience
- **Mobile App**: Native mobile application
- **Push Notifications**: Order status and personalized offers
- **Social Features**: Share favorites and recommendations
- **Gamification**: Rewards for frequent users and feedback providers

## 🔒 Privacy & Security

### Data Protection
- **Local Storage**: All learning data stored locally by default
- **Anonymization**: User data can be anonymized for privacy
- **Data Control**: Users can view, modify, or delete their data
- **Consent Management**: Clear consent for data usage and learning

### Security Features
- **Session Management**: Secure session handling
- **Input Validation**: Prevents injection attacks
- **Rate Limiting**: Prevents abuse and spam
- **Error Handling**: Graceful error recovery

## 🤝 Contributing

### Development Guidelines
1. Follow Python PEP 8 style guidelines
2. Add comprehensive tests for new features
3. Document all new functionality
4. Ensure learning algorithms are explainable
5. Maintain user privacy and data protection

### Learning Algorithm Contributions
- Implement new reinforcement learning strategies
- Add new NLP models and techniques
- Improve personalization algorithms
- Enhance feedback mechanisms

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- CUT (Central University of Technology) for the context and requirements
- NLTK and scikit-learn for NLP capabilities
- Flask for the web framework
- The open-source community for inspiration and tools

---

**Tengai** - Where AI meets appetite! 🍽️🧠

*Built with intelligence, powered by learning, served with care.*

# 🍽️ Tengai - Intelligent CUT Tuckshop Assistant

An advanced AI-powered chatbot for the Central University of Technology (CUT) Tuckshop that provides a personalized, conversational food ordering experience with natural language processing, machine learning, and user authentication.

## 🌟 Features

### Core Functionality
- **🤖 Intelligent Chatbot**: Natural language processing for conversational food ordering
- **🔐 User Authentication**: Secure registration and login system
- **🛒 Shopping Cart**: Add, view, and manage items with personalized responses
- **💳 Order Management**: Checkout process with order tracking and status updates
- **📱 Modern Web Interface**: Responsive chat UI with product cards and login modal
- **💾 Persistent Memory**: Chat history and user preferences stored across sessions

### Advanced Intelligence
- **🧠 Learning System**: Reinforcement learning that improves responses based on user feedback
- **🎯 Personalization**: Recommendations based on order history and preferences
- **🍯 Appetizing Responses**: Restaurant-style, waiter-like conversational experience
- **📊 Smart Search**: Natural language product search with enhanced results
- **🔄 Context Awareness**: Maintains conversation flow and remembers user context

## 🚀 Getting Started

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/AlphaZigy/Tengai.git
   cd Tengai
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**
   - On Windows:
     ```powershell
     venv\Scripts\Activate.ps1
     ```
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Download NLTK data (first time only)**
   ```python
   python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
   ```

6. **Run the application**
   ```bash
   python app.py
   ```

7. **Open your browser**
   Navigate to `http://localhost:5000` to start using Tengai!

## 🏗️ Project Structure

```
tengai/
├── app/                          # Core application modules
│   ├── __init__.py
│   ├── auth.py                   # User authentication and session management
│   ├── chatbot.py               # Main chatbot logic and response handling
│   ├── database.py              # Database models and operations
│   ├── nlp_engine.py            # Natural language processing engine
│   ├── products.py              # Product management and search
│   ├── cart.py                  # Shopping cart operations
│   ├── learning_system.py       # Reinforcement learning and adaptation
│   └── memory_system.py         # User memory and preferences
├── templates/
│   └── chat.html                # Main chat interface
├── static/                      # CSS, JavaScript, and assets
├── data/                        # Product data and training data
├── app.py                       # Flask web server and main application
├── requirements.txt             # Python dependencies
├── tengai.db                    # SQLite database (auto-created)
├── INTELLIGENT_FEATURES.md      # Detailed AI capabilities documentation
└── README.md                    # This file
```

## 💻 Technical Stack

- **Backend**: Flask (Python web framework)
- **Database**: SQLite with comprehensive schema
- **NLP**: NLTK, scikit-learn for intent classification and entity extraction
- **ML**: Reinforcement learning with Q-learning for response optimization
- **Frontend**: Modern HTML5/CSS3/JavaScript with responsive design
- **Authentication**: Secure session-based authentication with password hashing

## 🎯 How to Use

### First Time Setup
1. Visit the application in your browser
2. Click "Login" to open the authentication modal
3. Register a new account with your details
4. Start chatting with Tengai!

### Ordering Food
1. **Search for products**: "Show me sandwiches" or "What drinks do you have?"
2. **Add to cart**: Click "Add to Cart" on product cards or say "Add chicken sandwich to cart"
3. **View cart**: "Show my cart" or "What's in my cart?"
4. **Checkout**: "I want to checkout" or click checkout from cart view
5. **Track orders**: "Track my order" or "What's my order status?"

### Natural Language Examples
- "I'm hungry, what do you recommend?"
- "Add 2 chicken sandwiches and 1 coke to my cart"
- "Show me healthy options under R50"
- "I want to order the same as last time"
- "Cancel my last order"

## 🗄️ Database Schema

The application uses SQLite with the following main tables:
- **users**: User accounts and preferences
- **user_sessions**: Login session management
- **chat_history**: Conversation history and context
- **shopping_cart**: Current cart items
- **orders**: Order history and tracking
- **order_items**: Individual items in orders
- **user_feedback**: Learning system feedback

## 🧠 AI & Learning Features

### Intelligent Responses
- Contextual understanding of food-related conversations
- Personalized product recommendations
- Appetizing, restaurant-style communication
- Memory of user preferences and dietary requirements

### Continuous Learning
- Q-learning algorithm that improves response strategies
- User feedback integration for better recommendations
- Pattern recognition for common ordering behaviors
- Adaptive personality based on user interaction style

For detailed AI capabilities, see [INTELLIGENT_FEATURES.md](INTELLIGENT_FEATURES.md)

## 🔧 Configuration

### Environment Variables
Create a `.env` file for production settings:
```env
FLASK_ENV=production
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///tengai.db
```

### Product Data
Products are stored in `data/` directory. Update `data/products.json` to modify available items.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues, questions, or contributions:
- Create an issue on GitHub
- Contact the development team
- Check the documentation in `INTELLIGENT_FEATURES.md`

## 🙏 Acknowledgments

- Central University of Technology (CUT) for inspiration
- Flask community for excellent documentation
- NLTK team for natural language processing tools
- All contributors and testers

## Author

**Alpha Zigara**
- 📧 Email: info@dubzig.co.zw
- 🌐 Website: www.dubzig.co.zw
- 🐙 GitHub: [@AlphaZigy](https://github.com/AlphaZigy)

## Repository

[https://github.com/AlphaZigy/Tengai](https://github.com/AlphaZigy/Tengai)

---

**Tengai** - Making food ordering at CUT Tuckshop a delightful, intelligent experience! 🍕🤖
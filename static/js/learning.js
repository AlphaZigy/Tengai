/* Enhanced Tengai Chatbot with Learning and Feedback */

class TengaiChatbot {
    constructor() {
        this.conversationHistory = [];
        this.isTyping = false;
        this.userPreferences = {};
        this.learningStats = {};
        this.currentMessageIndex = 0;
        
        this.initializeElements();
        this.bindEvents();
        this.loadUserPreferences();
        this.showWelcomeMessage();
    }
    
    initializeElements() {
        this.chatContainer = document.getElementById('chat-container');
        this.messagesContainer = document.getElementById('messages');
        this.messageInput = document.getElementById('message-input');
        this.sendButton = document.getElementById('send-button');
        this.suggestionsContainer = document.getElementById('suggestions');
        this.typingIndicator = document.getElementById('typing-indicator');
        
        // Create memory indicator
        this.createMemoryIndicator();
    }
    
    createMemoryIndicator() {
        const memoryIndicator = document.createElement('div');
        memoryIndicator.className = 'memory-indicator';
        memoryIndicator.innerHTML = '<span class="icon">🧠</span>Learning...';
        memoryIndicator.style.display = 'none';
        document.body.appendChild(memoryIndicator);
        this.memoryIndicator = memoryIndicator;
    }
    
    bindEvents() {
        this.sendButton.addEventListener('click', () => this.sendMessage());
        this.messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        // Auto-resize textarea
        this.messageInput.addEventListener('input', () => {
            this.messageInput.style.height = 'auto';
            this.messageInput.style.height = this.messageInput.scrollHeight + 'px';
        });
    }
    
    async loadUserPreferences() {
        try {
            const response = await fetch('/api/user/preferences');
            if (response.ok) {
                this.userPreferences = await response.json();
                this.updateMemoryIndicator();
            }
        } catch (error) {
            console.error('Failed to load user preferences:', error);
        }
    }
    
    async updateLearningStats() {
        try {
            const response = await fetch('/api/learning/stats');
            if (response.ok) {
                this.learningStats = await response.json();
                this.updateMemoryIndicator();
            }
        } catch (error) {
            console.error('Failed to load learning stats:', error);
        }
    }
    
    updateMemoryIndicator() {
        const totalPrefs = Object.keys(this.userPreferences).length;
        const totalOrders = this.learningStats.user_stats?.total_orders || 0;
        
        if (totalPrefs > 0 || totalOrders > 0) {
            this.memoryIndicator.innerHTML = `
                <span class="icon">🧠</span>
                ${totalOrders} orders, ${totalPrefs} preferences learned
            `;
            this.memoryIndicator.style.display = 'block';
        }
    }
    
    showWelcomeMessage() {
        const welcomeMessage = {
            text: "Hi! I'm **Tengai**, your intelligent CUT Tuckshop assistant! 🛒\\n\\nI learn from your preferences and get smarter with each interaction. Try asking me about food, placing orders, or getting personalized recommendations!",
            suggestions: [
                "🔍 Search for food",
                "💡 Get recommendations",
                "🛒 View my cart",
                "❓ How does learning work?"
            ]
        };
        
        this.addMessage(welcomeMessage, 'bot');
    }
    
    async sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message || this.isTyping) return;
        
        // Clear input and reset height
        this.messageInput.value = '';
        this.messageInput.style.height = 'auto';
        
        // Add user message
        this.addMessage({ text: message }, 'user');
        
        // Show typing indicator
        this.showTypingIndicator();
        
        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message: message })
            });
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const data = await response.json();
            
            // Hide typing indicator
            this.hideTypingIndicator();
            
            // Add bot response
            this.addMessage(data, 'bot');
            
            // Update learning stats
            this.updateLearningStats();
            
        } catch (error) {
            console.error('Error sending message:', error);
            this.hideTypingIndicator();
            
            this.addMessage({
                text: "🚫 Sorry, I'm having trouble connecting. Please try again!",
                suggestions: ["🔄 Retry", "❓ Get help"]
            }, 'bot');
        }
    }
    
    addMessage(data, sender) {
        const messageElement = document.createElement('div');
        messageElement.className = `message ${sender}`;
        
        // Store message index for feedback
        const messageIndex = this.conversationHistory.length;
        messageElement.dataset.messageIndex = messageIndex;
        
        let messageContent = '';
        
        if (sender === 'user') {
            messageContent = `
                <div class="message-content">
                    <div class="message-text">${this.formatText(data.text)}</div>
                </div>
            `;
        } else {
            messageContent = `
                <div class="message-content">
                    <div class="message-text">${this.formatText(data.text)}</div>
                    ${data.confidence ? `<div class="confidence-indicator confidence-${this.getConfidenceLevel(data.confidence)}">Confidence: ${Math.round(data.confidence * 100)}%</div>` : ''}
                </div>
            `;
            
            // Create message actions container for feedback and suggestions
            let actionsContent = '';
            
            // Add products if present
            if (data.products && data.products.length > 0) {
                actionsContent += this.createProductGrid(data.products);
            }
            
            // Add suggestions if present
            if (data.suggestions && data.suggestions.length > 0) {
                const isAdaptive = data.strategy === 'personalized_recommendation';
                actionsContent += this.createSuggestions(data.suggestions, isAdaptive);
            }
            
            // Add feedback buttons for bot messages
            actionsContent += this.createFeedbackButtons(messageIndex);
            
            if (actionsContent) {
                messageContent += `<div class="message-actions">${actionsContent}</div>`;
            }
        }
        
        messageElement.innerHTML = messageContent;
        this.messagesContainer.appendChild(messageElement);
        
        // Store in conversation history
        this.conversationHistory.push({
            message: data,
            sender: sender,
            timestamp: new Date(),
            messageIndex: messageIndex
        });
        
        // Scroll to bottom
        this.scrollToBottom();
        
        // Bind suggestion click events
        this.bindSuggestionEvents(messageElement);
        
        // Bind feedback events for bot messages
        if (sender === 'bot') {
            this.bindFeedbackEvents(messageElement, messageIndex);
        }
    }
    
    getConfidenceLevel(confidence) {
        if (confidence >= 0.8) return 'high';
        if (confidence >= 0.5) return 'medium';
        return 'low';
    }
    
    createFeedbackButtons(messageIndex) {
        return `
            <div class="feedback-buttons">
                <button class="feedback-btn positive" data-action="helpful" data-index="${messageIndex}">
                    👍 Helpful
                </button>
                <button class="feedback-btn negative" data-action="not-helpful" data-index="${messageIndex}">
                    👎 Not Helpful
                </button>
                <button class="feedback-btn" data-action="improve" data-index="${messageIndex}">
                    � Suggest
                </button>
            </div>
        `;
    }
    
    bindFeedbackEvents(messageElement, messageIndex) {
        const feedbackButtons = messageElement.querySelectorAll('.feedback-btn');
        feedbackButtons.forEach(button => {
            button.addEventListener('click', (e) => {
                const action = e.target.dataset.action;
                this.handleFeedback(messageIndex, action);
            });
        });
    }
    
    async handleFeedback(messageIndex, action) {
        let satisfactionScore;
        let feedbackMessage;
        
        switch (action) {
            case 'helpful':
                satisfactionScore = 5;
                feedbackMessage = "Thanks! This helps me learn your preferences.";
                break;
            case 'not-helpful':
                satisfactionScore = 2;
                feedbackMessage = "Thanks for letting me know. I'll try to improve!";
                break;
            case 'improve':
                this.showFeedbackModal(messageIndex);
                return;
        }
        
        try {
            // Disable the clicked button
            const buttons = document.querySelectorAll(`[data-index="${messageIndex}"]`);
            buttons.forEach(btn => {
                btn.classList.add('active');
                btn.disabled = true;
            });
            
            const response = await fetch('/api/feedback', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    message_index: messageIndex,
                    satisfaction_score: satisfactionScore
                })
            });
            
            if (response.ok) {
                const result = await response.json();
                if (window.showToast) {
                    window.showToast(feedbackMessage, 'success', 2500);
                }
                this.updateLearningStats();
            }
        } catch (error) {
            console.error('Failed to submit feedback:', error);
            if (window.showToast) {
                window.showToast('Failed to submit feedback. Please try again.', 'error');
            }
        }
    }
    
    showFeedbackModal(messageIndex) {
        const modal = document.createElement('div');
        modal.className = 'feedback-modal';
        modal.innerHTML = `
            <div class="feedback-modal-content">
                <h3>🎯 Help Tengai Learn Better</h3>
                <p>How satisfied were you with this response?</p>
                
                <div class="satisfaction-rating">
                    ${[1,2,3,4,5].map(i => `<span class="star-rating" data-rating="${i}">⭐</span>`).join('')}
                </div>
                
                <div style="margin: 15px 0;">
                    <label for="intent-correction">What did you actually want?</label>
                    <select id="intent-correction" style="width: 100%; padding: 8px; margin-top: 5px; border-radius: 4px; border: 1px solid #ddd;">
                        <option value="">Select correct intent (optional)</option>
                        <option value="search_product">Search for products</option>
                        <option value="add_to_cart">Add to cart</option>
                        <option value="view_cart">View cart</option>
                        <option value="place_order">Place order</option>
                        <option value="get_recommendations">Get recommendations</option>
                        <option value="help">Get help</option>
                        <option value="greeting">Say hello</option>
                    </select>
                </div>
                
                <div style="margin: 15px 0;">
                    <label for="feedback-text">Additional feedback (optional):</label>
                    <textarea id="feedback-text" style="width: 100%; padding: 8px; margin-top: 5px; border-radius: 4px; border: 1px solid #ddd; min-height: 60px;" placeholder="Tell me how I can improve..."></textarea>
                </div>
                
                <div style="display: flex; gap: 10px; justify-content: flex-end; margin-top: 20px;">
                    <button id="cancel-feedback" style="padding: 8px 16px; background: #6c757d; color: white; border: none; border-radius: 4px; cursor: pointer;">Cancel</button>
                    <button id="submit-feedback" style="padding: 8px 16px; background: #007bff; color: white; border: none; border-radius: 4px; cursor: pointer;">Submit Feedback</button>
                </div>
            </div>
        `;
        
        document.body.appendChild(modal);
        
        let selectedRating = 0;
        
        // Star rating interaction
        const stars = modal.querySelectorAll('.star-rating');
        stars.forEach((star, index) => {
            star.addEventListener('click', () => {
                selectedRating = index + 1;
                stars.forEach((s, i) => {
                    s.classList.toggle('active', i < selectedRating);
                });
            });
        });
        
        // Submit feedback
        modal.querySelector('#submit-feedback').addEventListener('click', async () => {
            if (selectedRating === 0) {
                alert('Please select a satisfaction rating');
                return;
            }
            
            const correctedIntent = modal.querySelector('#intent-correction').value;
            const feedbackText = modal.querySelector('#feedback-text').value;
            
            try {
                this.showMemoryUpdate();
                
                const response = await fetch('/api/feedback', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        message_index: messageIndex,
                        satisfaction_score: selectedRating,
                        corrected_intent: correctedIntent || null,
                        feedback_text: feedbackText
                    })
                });
                
                if (response.ok) {
                    const result = await response.json();
                    this.showFeedbackThankYou(result.message);
                    this.updateLearningStats();
                }
                
                document.body.removeChild(modal);
            } catch (error) {
                console.error('Failed to submit detailed feedback:', error);
            } finally {
                this.hideMemoryUpdate();
            }
        });
        
        // Cancel feedback
        modal.querySelector('#cancel-feedback').addEventListener('click', () => {
            document.body.removeChild(modal);
        });
        
        // Close on background click
        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                document.body.removeChild(modal);
            }
        });
    }
    
    showMemoryUpdate() {
        this.memoryIndicator.style.display = 'block';
        this.memoryIndicator.classList.add('learning-update');
        this.memoryIndicator.innerHTML = '<span class="icon">🧠</span>Learning from feedback...';
    }
    
    hideMemoryUpdate() {
        this.memoryIndicator.classList.remove('learning-update');
        this.updateMemoryIndicator();
    }
    
    showFeedbackThankYou(message) {
        // This method is no longer needed as we use toast notifications
        // Keep for backward compatibility but don't show messages
    }
    
    createProductGrid(products) {
        const isPersonalized = products.some(p => p.recommended || p.frequently_ordered);
        
        let productHTML = '<div class="products-grid">';
        
        products.forEach(product => {
            const cardClass = product.recommended ? 'recommended' : 
                            product.frequently_ordered ? 'frequently-ordered' : '';
            
            productHTML += `
                <div class="product-card ${cardClass}" data-product-id="${product.id}">
                    <div class="product-info">
                        <h4>${product.name}</h4>
                        <p class="product-category">${product.category}</p>
                        <p class="product-price">R${product.price.toFixed(2)}</p>
                        ${product.description ? `<p class="product-description">${product.description}</p>` : ''}
                    </div>
                    <button class="add-to-cart-btn" data-product-id="${product.id}">
                        Add to Cart
                    </button>
                </div>
            `;
        });
        
        productHTML += '</div>';
        
        if (isPersonalized) {
            productHTML = `<div class="recommendation-highlight">
                <span class="icon">🎯</span>
                <strong>Personalized recommendations based on your preferences:</strong>
            </div>` + productHTML;
        }
        
        return productHTML;
    }
    
    createSuggestions(suggestions, isAdaptive = false) {
        const containerClass = isAdaptive ? 'suggestions adaptive' : 'suggestions';
        const title = isAdaptive ? 'Suggestions for you:' : 'Try asking:';
        
        let suggestionsHTML = `<div class="${containerClass}">`;
        suggestionsHTML += `<div class="suggestions-title">${title}</div>`;
        
        suggestions.forEach(suggestion => {
            suggestionsHTML += `
                <button class="suggestion-btn" data-suggestion="${suggestion}">
                    ${suggestion}
                </button>
            `;
        });
        
        suggestionsHTML += '</div>';
        return suggestionsHTML;
    }
    
    bindSuggestionEvents(messageElement) {
        const suggestionButtons = messageElement.querySelectorAll('.suggestion-btn');
        suggestionButtons.forEach(btn => {
            btn.addEventListener('click', () => {
                this.messageInput.value = btn.dataset.suggestion;
                this.sendMessage();
            });
        });
        
        const addToCartButtons = messageElement.querySelectorAll('.add-to-cart-btn');
        addToCartButtons.forEach(btn => {
            btn.addEventListener('click', () => {
                const productId = btn.dataset.productId;
                const productCard = btn.closest('.product-card');
                const productName = productCard.querySelector('h4').textContent;
                
                this.messageInput.value = `Add ${productName} to cart`;
                this.sendMessage();
            });
        });
    }
    
    formatText(text) {
        // Convert markdown-style formatting to HTML
        return text
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            .replace(/\\n/g, '<br>')
            .replace(/`(.*?)`/g, '<code>$1</code>');
    }
    
    showTypingIndicator() {
        this.isTyping = true;
        this.typingIndicator.style.display = 'flex';
        this.typingIndicator.className = 'typing-indicator learning';
        this.scrollToBottom();
    }
    
    hideTypingIndicator() {
        this.isTyping = false;
        this.typingIndicator.style.display = 'none';
    }
    
    scrollToBottom() {
        setTimeout(() => {
            this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
        }, 100);
    }
}

// Initialize the chatbot when the page loads
document.addEventListener('DOMContentLoaded', () => {
    window.tengaiChatbot = new TengaiChatbot();
});

// Periodically update learning stats
setInterval(() => {
    if (window.tengaiChatbot) {
        window.tengaiChatbot.updateLearningStats();
    }
}, 30000); // Every 30 seconds

class ScriptSmithApp {
    constructor() {
        this.conversationId = null;
        this.chatMessages = document.getElementById('chatMessages');
        this.userInput = document.getElementById('userInput');
        this.sendBtn = document.getElementById('sendBtn');
        this.genreSelect = document.getElementById('genreSelect');
        this.featureSelect = document.getElementById('featureSelect');
        this.newConversationBtn = document.getElementById('newConversationBtn');
        this.exportBtn = document.getElementById('exportBtn');
        this.messageHistory = [];
        
        this.initEventListeners();
    }
    
    initEventListeners() {
        this.sendBtn.addEventListener('click', () => this.sendMessage());
        
        this.userInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        this.newConversationBtn.addEventListener('click', () => this.newConversation());
        
        this.exportBtn.addEventListener('click', () => this.exportScript());
        
        const exampleBtns = document.querySelectorAll('.example-btn');
        exampleBtns.forEach(btn => {
            btn.addEventListener('click', () => {
                const prompt = btn.getAttribute('data-prompt');
                this.userInput.value = prompt;
                this.sendMessage();
            });
        });
        
        this.userInput.addEventListener('input', () => {
            this.adjustTextareaHeight();
        });
    }
    
    adjustTextareaHeight() {
        this.userInput.style.height = 'auto';
        this.userInput.style.height = Math.min(this.userInput.scrollHeight, 200) + 'px';
    }
    
    async sendMessage() {
        const message = this.userInput.value.trim();
        
        if (!message) {
            return;
        }
        
        const genre = this.genreSelect.value;
        const featureType = this.featureSelect.value;
        
        this.clearWelcomeMessage();
        
        this.addMessage(message, 'user');
        
        this.userInput.value = '';
        this.adjustTextareaHeight();
        this.userInput.focus();
        
        this.showTypingIndicator();
        this.setInputsDisabled(true);
        
        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    message: message,
                    conversation_id: this.conversationId,
                    genre: genre,
                    feature_type: featureType
                })
            });
            
            const data = await response.json();
            
            this.hideTypingIndicator();
            
            if (data.error) {
                this.addMessage('Error: ' + data.error, 'ai');
            } else {
                this.conversationId = data.conversation_id;
                this.addMessage(data.response, 'ai');
                this.messageHistory.push({
                    user: message,
                    ai: data.response
                });
                this.exportBtn.disabled = false;
            }
        } catch (error) {
            this.hideTypingIndicator();
            this.addMessage('Connection error. Please check your internet connection and try again.', 'ai');
            console.error('Error:', error);
        } finally {
            this.setInputsDisabled(false);
        }
    }
    
    clearWelcomeMessage() {
        const welcomeMessage = this.chatMessages.querySelector('.welcome-message');
        if (welcomeMessage) {
            welcomeMessage.remove();
        }
    }
    
    addMessage(content, type) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${type}-message`;
        
        const avatar = type === 'user' ? '👤' : '🎬';
        const author = type === 'user' ? 'You' : 'ScriptSmith';
        
        messageDiv.innerHTML = `
            <div class="message-header">
                <div class="message-avatar">${avatar}</div>
                <span class="message-author">${author}</span>
            </div>
            <div class="message-content">${this.formatContent(content)}</div>
        `;
        
        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
    }
    
    formatContent(content) {
        content = content.replace(/</g, '&lt;').replace(/>/g, '&gt;');
        
        const lines = content.split('\n');
        let formatted = '';
        let inCodeBlock = false;
        
        for (let line of lines) {
            if (line.trim().startsWith('```')) {
                if (inCodeBlock) {
                    formatted += '</pre>';
                    inCodeBlock = false;
                } else {
                    formatted += '<pre>';
                    inCodeBlock = true;
                }
            } else if (inCodeBlock) {
                formatted += line + '\n';
            } else {
                if (line.trim() === '') {
                    formatted += '<br>';
                } else {
                    formatted += '<p>' + line + '</p>';
                }
            }
        }
        
        if (inCodeBlock) {
            formatted += '</pre>';
        }
        
        return formatted;
    }
    
    showTypingIndicator() {
        const typingDiv = document.createElement('div');
        typingDiv.className = 'typing-indicator';
        typingDiv.id = 'typingIndicator';
        typingDiv.innerHTML = `
            <div class="message-header">
                <div class="message-avatar">🎬</div>
                <span class="message-author">ScriptSmith</span>
            </div>
            <div class="message-content">
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
            </div>
        `;
        this.chatMessages.appendChild(typingDiv);
        this.scrollToBottom();
    }
    
    hideTypingIndicator() {
        const typingIndicator = document.getElementById('typingIndicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }
    
    scrollToBottom() {
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
    }
    
    setInputsDisabled(disabled) {
        this.sendBtn.disabled = disabled;
        this.userInput.disabled = disabled;
        this.genreSelect.disabled = disabled;
        this.featureSelect.disabled = disabled;
    }
    
    async newConversation() {
        try {
            const response = await fetch('/api/new-conversation', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            const data = await response.json();
            this.conversationId = data.conversation_id;
            
            this.chatMessages.innerHTML = `
                <div class="welcome-message">
                    <h2>Welcome to ScriptSmith</h2>
                    <p>I'm your AI scriptwriting assistant, ready to help you create professional movie scripts.</p>
                    <div class="welcome-features">
                        <div class="feature-card">
                            <span class="feature-icon">💬</span>
                            <h4>Dialogue Creation</h4>
                            <p>Natural, character-driven conversations</p>
                        </div>
                        <div class="feature-card">
                            <span class="feature-icon">🎭</span>
                            <h4>Scene Structure</h4>
                            <p>Professional screenplay formatting</p>
                        </div>
                        <div class="feature-card">
                            <span class="feature-icon">👤</span>
                            <h4>Character Development</h4>
                            <p>Complex, multi-dimensional characters</p>
                        </div>
                        <div class="feature-card">
                            <span class="feature-icon">📖</span>
                            <h4>Story Structure</h4>
                            <p>Three-act structure and plot points</p>
                        </div>
                    </div>
                    <p class="start-prompt">Ask me anything about your script, or use the example prompts to get started!</p>
                </div>
            `;
            
            this.messageHistory = [];
            this.exportBtn.disabled = true;
            
        } catch (error) {
            console.error('Error creating new conversation:', error);
        }
    }
    
    async exportScript() {
        if (this.messageHistory.length === 0) {
            return;
        }
        
        let scriptContent = '';
        this.messageHistory.forEach((msg, index) => {
            scriptContent += `\n\n=== Exchange ${index + 1} ===\n\n`;
            scriptContent += `PROMPT:\n${msg.user}\n\n`;
            scriptContent += `GENERATED CONTENT:\n${msg.ai}\n`;
        });
        
        const title = prompt('Enter a title for your script:', 'My Script') || 'Untitled Script';
        
        try {
            const response = await fetch('/api/export', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    script_content: scriptContent,
                    title: title
                })
            });
            
            if (response.ok) {
                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = `${title}.txt`;
                document.body.appendChild(a);
                a.click();
                window.URL.revokeObjectURL(url);
                document.body.removeChild(a);
            } else {
                alert('Error exporting script. Please try again.');
            }
        } catch (error) {
            console.error('Error exporting script:', error);
            alert('Error exporting script. Please try again.');
        }
    }
}

document.addEventListener('DOMContentLoaded', () => {
    new ScriptSmithApp();
});

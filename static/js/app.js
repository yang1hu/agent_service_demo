/**
 * 智能客服系统前端应用
 */

class CustomerServiceApp {
    constructor() {
        this.currentSessionId = this.generateSessionId();
        this.apiBase = '/api';
        this.messagesContainer = document.getElementById('messagesContainer');
        this.messageInput = document.getElementById('messageInput');
        this.sendBtn = document.getElementById('sendBtn');
        
        this.init();
    }
    
    /**
     * 初始化应用
     */
    init() {
        // 自动调整输入框高度
        this.messageInput.addEventListener('input', () => {
            this.messageInput.style.height = 'auto';
            this.messageInput.style.height = this.messageInput.scrollHeight + 'px';
        });
        
        // 加载会话列表
        this.loadSessions();
        
        console.log('智能客服系统已初始化');
    }
    
    /**
     * 生成会话ID
     */
    generateSessionId() {
        return 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    }
    
    /**
     * 处理键盘事件
     */
    handleKeyDown(event) {
        if (event.key === 'Enter' && !event.shiftKey) {
            event.preventDefault();
            this.sendMessage();
        }
    }
    
    /**
     * 发送消息
     */
    async sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message) return;
        
        // 清空输入框
        this.messageInput.value = '';
        this.messageInput.style.height = 'auto';
        
        // 隐藏欢迎消息
        this.hideWelcomeMessage();
        
        // 显示用户消息
        this.addMessage('user', message);
        
        // 显示打字指示器
        this.showTypingIndicator();
        
        // 禁用发送按钮
        this.sendBtn.disabled = true;
        
        try {
            // 发送请求到后端
            const response = await fetch(`${this.apiBase}/chat`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    message: message,
                    session_id: this.currentSessionId,
                    stream: false
                })
            });
            
            if (!response.ok) {
                throw new Error('请求失败');
            }
            
            const data = await response.json();
            
            // 移除打字指示器
            this.hideTypingIndicator();
            
            // 显示AI响应
            this.addMessage('assistant', data.response);
            
        } catch (error) {
            console.error('发送消息失败:', error);
            this.hideTypingIndicator();
            this.addMessage('assistant', '抱歉，发生了错误。请稍后重试。');
        } finally {
            // 启用发送按钮
            this.sendBtn.disabled = false;
            this.messageInput.focus();
        }
    }
    
    /**
     * 发送快速问题
     */
    sendQuickQuestion(question) {
        this.messageInput.value = question;
        this.sendMessage();
    }
    
    /**
     * 添加消息到界面
     */
    addMessage(role, content) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${role}`;
        
        const avatar = document.createElement('div');
        avatar.className = 'message-avatar';
        avatar.textContent = role === 'user' ? '我' : 'AI';
        
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        contentDiv.textContent = content;
        
        messageDiv.appendChild(avatar);
        messageDiv.appendChild(contentDiv);
        
        this.messagesContainer.appendChild(messageDiv);
        this.scrollToBottom();
    }
    
    /**
     * 显示打字指示器
     */
    showTypingIndicator() {
        const indicator = document.createElement('div');
        indicator.className = 'message assistant';
        indicator.id = 'typingIndicator';
        
        const avatar = document.createElement('div');
        avatar.className = 'message-avatar';
        avatar.textContent = 'AI';
        
        const content = document.createElement('div');
        content.className = 'message-content';
        
        const typingDiv = document.createElement('div');
        typingDiv.className = 'typing-indicator';
        typingDiv.innerHTML = '<span class="typing-dot"></span><span class="typing-dot"></span><span class="typing-dot"></span>';
        
        content.appendChild(typingDiv);
        indicator.appendChild(avatar);
        indicator.appendChild(content);
        
        this.messagesContainer.appendChild(indicator);
        this.scrollToBottom();
    }
    
    /**
     * 隐藏打字指示器
     */
    hideTypingIndicator() {
        const indicator = document.getElementById('typingIndicator');
        if (indicator) {
            indicator.remove();
        }
    }
    
    /**
     * 隐藏欢迎消息
     */
    hideWelcomeMessage() {
        const welcomeMsg = this.messagesContainer.querySelector('.welcome-message');
        if (welcomeMsg) {
            welcomeMsg.style.display = 'none';
        }
    }
    
    /**
     * 滚动到底部
     */
    scrollToBottom() {
        this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
    }
    
    /**
     * 新建对话
     */
    newChat() {
        // 生成新的会话ID
        this.currentSessionId = this.generateSessionId();
        
        // 清空消息容器
        this.messagesContainer.innerHTML = `
            <div class="welcome-message">
                <div class="welcome-icon">
                    <svg width="64" height="64" viewBox="0 0 64 64" fill="none">
                        <circle cx="32" cy="32" r="28" fill="url(#gradient2)" opacity="0.2"/>
                        <circle cx="32" cy="32" r="20" fill="url(#gradient2)"/>
                        <path d="M32 20C26.477 20 22 24.477 22 30C22 32.5 23 34.8 24.6 36.6L22 44L29.4 41.4C31.2 43 33.5 44 36 44C41.523 44 46 39.523 46 34C46 28.477 41.523 24 36 24" stroke="white" stroke-width="2.5" stroke-linecap="round"/>
                        <defs>
                            <linearGradient id="gradient2" x1="4" y1="4" x2="60" y2="60">
                                <stop offset="0%" stop-color="#667eea"/>
                                <stop offset="100%" stop-color="#764ba2"/>
                            </linearGradient>
                        </defs>
                    </svg>
                </div>
                <h3>您好！我是智能客服助手</h3>
                <p>我可以帮您解答产品问题、查询订单状态、处理售后服务等。请随时向我提问！</p>
                
                <div class="quick-questions">
                    <h4>快速提问</h4>
                    <div class="question-cards">
                        <button class="question-card" onclick="app.sendQuickQuestion('产品有哪些特点？')">
                            <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                                <path d="M12 2L2 7L12 12L22 7L12 2Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                                <path d="M2 17L12 22L22 17" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                                <path d="M2 12L12 17L22 12" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                            </svg>
                            产品特点
                        </button>
                        <button class="question-card" onclick="app.sendQuickQuestion('如何查询订单？')">
                            <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                                <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2"/>
                                <path d="M9 11L11 13L15 9" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                            </svg>
                            订单查询
                        </button>
                        <button class="question-card" onclick="app.sendQuickQuestion('退换货政策是什么？')">
                            <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                                <path d="M3 9L12 2L21 9V20C21 20.5304 20.7893 21.0391 20.4142 21.4142C20.0391 21.7893 19.5304 22 19 22H5C4.46957 22 3.96086 21.7893 3.58579 21.4142C3.21071 21.0391 3 20.5304 3 20V9Z" stroke="currentColor" stroke-width="2"/>
                                <path d="M9 22V12H15V22" stroke="currentColor" stroke-width="2"/>
                            </svg>
                            退换货政策
                        </button>
                        <button class="question-card" onclick="app.sendQuickQuestion('如何联系售后？')">
                            <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                                <path d="M22 16.92V19.92C22 20.4696 21.5523 20.9167 21.0028 20.9202C18.0583 20.9568 15.1757 20.0653 12.7164 18.3564C10.4264 16.7797 8.57242 14.6267 7.34293 12.0879C5.71066 9.42617 4.90534 6.36163 5.00289 3.25738C5.01566 2.70754 5.46607 2.26 6.01594 2.26H9.01594C9.56823 2.26 10.0259 2.68397 10.0759 3.23218C10.1709 4.25107 10.3803 5.25629 10.6989 6.22454C10.8489 6.68362 10.6989 7.18677 10.3389 7.48677L8.88893 8.73677C10.3059 11.1768 12.4189 13.2898 14.8589 14.7068L16.1089 13.2568C16.4089 12.8968 16.9121 12.7468 17.3711 12.8968C18.3394 13.2154 19.3446 13.4248 20.3635 13.5198C20.9165 13.5698 21.3435 14.0335 21.3435 14.5918L22 16.92Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                            </svg>
                            联系售后
                        </button>
                    </div>
                </div>
            </div>
        `;
        
        // 重新加载会话列表
        this.loadSessions();
        
        console.log('新建对话:', this.currentSessionId);
    }
    
    /**
     * 清空当前会话
     */
    async clearCurrentSession() {
        if (!confirm('确定要清空当前对话吗？')) {
            return;
        }
        
        try {
            await fetch(`${this.apiBase}/sessions/${this.currentSessionId}`, {
                method: 'DELETE'
            });
            
            // 重新初始化界面
            this.newChat();
        } catch (error) {
            console.error('清空会话失败:', error);
            alert('清空会话失败，请重试');
        }
    }
    
    /**
     * 加载会话列表
     */
    async loadSessions() {
        try {
            const response = await fetch(`${this.apiBase}/sessions`);
            if (!response.ok) return;
            
            const sessions = await response.json();
            const sessionsList = document.getElementById('sessionsList');
            
            if (sessions.length === 0) {
                sessionsList.innerHTML = '<p style="color: var(--text-tertiary); font-size: 0.875rem; text-align: center; padding: 1rem;">暂无历史会话</p>';
                return;
            }
            
            sessionsList.innerHTML = sessions.map(session => `
                <div class="session-item ${session.session_id === this.currentSessionId ? 'active' : ''}" 
                     onclick="app.switchSession('${session.session_id}')">
                    <div style="font-size: 0.875rem; font-weight: 500;">会话 ${session.session_id.substr(-8)}</div>
                    <div style="font-size: 0.75rem; color: var(--text-tertiary); margin-top: 0.25rem;">
                        ${session.message_count} 条消息
                    </div>
                </div>
            `).join('');
        } catch (error) {
            console.error('加载会话列表失败:', error);
        }
    }
    
    /**
     * 切换会话
     */
    async switchSession(sessionId) {
        this.currentSessionId = sessionId;
        
        // 清空当前消息
        this.messagesContainer.innerHTML = '';
        
        try {
            // 加载会话历史
            const response = await fetch(`${this.apiBase}/sessions/${sessionId}/history`);
            if (!response.ok) throw new Error('加载历史失败');
            
            const history = await response.json();
            
            if (history.length === 0) {
                this.newChat();
                return;
            }
            
            // 显示历史消息
            history.forEach(msg => {
                this.addMessage(msg.role === 'user' ? 'user' : 'assistant', msg.content);
            });
            
            // 更新会话列表高亮
            this.loadSessions();
            
        } catch (error) {
            console.error('切换会话失败:', error);
            this.newChat();
        }
    }
}

// 初始化应用
const app = new CustomerServiceApp();

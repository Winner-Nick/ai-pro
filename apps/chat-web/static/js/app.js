/**
 * AI Pro Chat Web - 前端交互逻辑
 * 
 * 负责处理用户界面交互、API 调用和状态管理
 */

class ChatApp {
    constructor() {
        this.chatHistory = [];
        this.isLoading = false;
        this.config = {
            model: 'anthropic/claude-3.5-sonnet',
            maxTokens: 500,
            temperature: 0.7,
            has_api_key: false
        };
        
        this.init();
    }
    
    /**
     * 初始化应用
     */
    async init() {
        this.bindEvents();
        this.setupAutoResize();
        await this.loadConfig();
        await this.loadModels();
        this.updateUI();
    }
    
    /**
     * 绑定事件处理器
     */
    bindEvents() {
        // 消息输入相关
        const messageInput = document.getElementById('messageInput');
        const sendBtn = document.getElementById('sendBtn');
        
        messageInput.addEventListener('input', () => this.handleInputChange());
        messageInput.addEventListener('keydown', (e) => this.handleKeyDown(e));
        sendBtn.addEventListener('click', () => this.sendMessage());
        
        // 头部按钮
        document.getElementById('configBtn').addEventListener('click', () => this.showConfigModal());
        document.getElementById('clearBtn').addEventListener('click', () => this.clearChat());
        
        // 模态框相关
        document.getElementById('modalClose').addEventListener('click', () => this.hideConfigModal());
        document.getElementById('modalCancel').addEventListener('click', () => this.hideConfigModal());
        document.getElementById('modalSave').addEventListener('click', () => this.saveConfig());
        
        // 点击模态框背景关闭
        document.getElementById('configModal').addEventListener('click', (e) => {
            if (e.target.id === 'configModal') {
                this.hideConfigModal();
            }
        });
        
        // ESC 键关闭模态框
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                this.hideConfigModal();
            }
        });
    }
    
    /**
     * 设置输入框自动调整高度
     */
    setupAutoResize() {
        const messageInput = document.getElementById('messageInput');
        
        messageInput.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = Math.min(this.scrollHeight, 120) + 'px';
        });
    }
    
    /**
     * 处理输入变化
     */
    handleInputChange() {
        const messageInput = document.getElementById('messageInput');
        const sendBtn = document.getElementById('sendBtn');
        const charCount = document.querySelector('.char-count');
        
        const length = messageInput.value.length;
        const maxLength = messageInput.getAttribute('maxlength');
        
        // 更新字符计数
        charCount.textContent = `${length}/${maxLength}`;
        
        // 更新发送按钮状态
        sendBtn.disabled = length === 0 || this.isLoading;
    }
    
    /**
     * 处理键盘事件
     */
    handleKeyDown(event) {
        if (event.key === 'Enter') {
            if (event.shiftKey) {
                // Shift + Enter: 换行
                return;
            } else {
                // Enter: 发送消息
                event.preventDefault();
                this.sendMessage();
            }
        }
    }
    
    /**
     * 发送消息
     */
    async sendMessage() {
        const messageInput = document.getElementById('messageInput');
        const message = messageInput.value.trim();
        
        if (!message || this.isLoading) {
            return;
        }
        
        if (!this.config.has_api_key) {
            this.showError('未配置 OpenRouter API 密钥，请在配置中检查设置');
            return;
        }
        
        // 添加用户消息到界面
        this.addMessage('user', message);
        
        // 清空输入框并重置高度
        messageInput.value = '';
        messageInput.style.height = 'auto';
        this.handleInputChange();
        
        // 显示加载状态
        this.setLoading(true);
        
        // 创建AI消息占位符
        const aiMessageElement = this.addStreamingMessage('assistant');
        
        try {
            // 调用流式 API
            const response = await fetch('/api/chat/stream', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    message: message,
                    history: this.chatHistory
                })
            });
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            // 处理流式响应
            await this.handleStreamResponse(response, aiMessageElement);
            
        } catch (error) {
            console.error('Chat API error:', error);
            this.showError('网络错误，请检查连接后重试');
            // 移除失败的AI消息占位符
            if (aiMessageElement) {
                aiMessageElement.remove();
            }
        } finally {
            this.setLoading(false);
        }
    }
    
    /**
     * 添加消息到界面
     */
    addMessage(role, content) {
        const messagesContainer = document.getElementById('messages');
        const messageDiv = document.createElement('div');
        const timestamp = new Date().toLocaleTimeString('zh-CN', { 
            hour12: false, 
            hour: '2-digit', 
            minute: '2-digit' 
        });
        
        messageDiv.className = `message ${role}-message`;
        messageDiv.innerHTML = `
            <div class="message-avatar">
                <i class="fas ${role === 'user' ? 'fa-user' : 'fa-robot'}"></i>
            </div>
            <div class="message-content">
                <div class="message-text">${this.formatMessage(content)}</div>
                <div class="message-time">${timestamp}</div>
            </div>
        `;
        
        messagesContainer.appendChild(messageDiv);
        
        // 添加到对话历史
        this.chatHistory.push({ role: role, content: content });
        
        // 滚动到底部
        this.scrollToBottom();
    }

    /**
     * 添加流式消息占位符
     */
    addStreamingMessage(role) {
        const messagesContainer = document.getElementById('messages');
        const messageDiv = document.createElement('div');
        const timestamp = new Date().toLocaleTimeString('zh-CN', { 
            hour12: false, 
            hour: '2-digit', 
            minute: '2-digit' 
        });
        
        messageDiv.className = `message ${role}-message streaming`;
        messageDiv.innerHTML = `
            <div class="message-avatar">
                <i class="fas ${role === 'user' ? 'fa-user' : 'fa-robot'}"></i>
            </div>
            <div class="message-content">
                <div class="message-text">
                    <span class="streaming-cursor">▋</span>
                </div>
                <div class="message-time">${timestamp}</div>
            </div>
        `;
        
        messagesContainer.appendChild(messageDiv);
        
        // 滚动到底部
        this.scrollToBottom();
        
        return messageDiv;
    }

    /**
     * 处理流式响应
     */
    async handleStreamResponse(response, messageElement) {
        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = '';
        let fullContent = '';
        
        try {
            while (true) {
                const { done, value } = await reader.read();
                
                if (done) {
                    break;
                }
                
                // 解码新数据并添加到缓冲区
                buffer += decoder.decode(value, { stream: true });
                
                // 处理完整的数据行
                const lines = buffer.split('\n');
                buffer = lines.pop(); // 保留不完整的行
                
                for (const line of lines) {
                    if (line.trim() === '') continue;
                    
                    // 解析数据行
                    if (line.startsWith('data: ')) {
                        try {
                            const data = JSON.parse(line.slice(6));
                            
                            switch (data.type) {
                                case 'start':
                                    // 开始流式输出，移除光标
                                    this.setStreamingCursor(messageElement, false);
                                    break;
                                    
                                case 'content':
                                    // 添加内容到消息
                                    fullContent += data.content;
                                    this.updateStreamingMessage(messageElement, fullContent);
                                    break;
                                    
                                case 'end':
                                    // 结束流式输出
                                    this.finishStreamingMessage(messageElement, fullContent);
                                    return;
                                    
                                case 'error':
                                    // 处理错误
                                    throw new Error(data.content);
                            }
                        } catch (parseError) {
                            console.error('Failed to parse stream data:', parseError);
                        }
                    }
                }
            }
        } catch (error) {
            console.error('Stream reading error:', error);
            throw error;
        } finally {
            reader.releaseLock();
        }
    }

    /**
     * 更新流式消息内容
     */
    updateStreamingMessage(messageElement, content) {
        const messageText = messageElement.querySelector('.message-text');
        messageText.innerHTML = this.formatMessage(content) + '<span class="streaming-cursor">▋</span>';
        
        // 滚动到底部
        this.scrollToBottom();
    }

    /**
     * 完成流式消息
     */
    finishStreamingMessage(messageElement, content) {
        const messageText = messageElement.querySelector('.message-text');
        messageText.innerHTML = this.formatMessage(content);
        
        // 移除流式样式
        messageElement.classList.remove('streaming');
        
        // 添加到对话历史
        this.chatHistory.push({ role: 'assistant', content: content });
        
        // 滚动到底部
        this.scrollToBottom();
    }

    /**
     * 设置流式光标显示
     */
    setStreamingCursor(messageElement, show) {
        const cursor = messageElement.querySelector('.streaming-cursor');
        if (cursor) {
            cursor.style.display = show ? 'inline' : 'none';
        }
    }
    
    /**
     * 格式化消息内容
     */
    formatMessage(content) {
        // 基本的文本格式化，防止 XSS
        return content
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/\n/g, '<br>');
    }
    
    /**
     * 显示错误消息
     */
    showError(message) {
        this.addMessage('assistant', `❌ 错误: ${message}`);
    }
    
    /**
     * 滚动到底部
     */
    scrollToBottom() {
        const messagesContainer = document.getElementById('messages');
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }
    
    /**
     * 设置加载状态
     */
    setLoading(loading) {
        this.isLoading = loading;
        const sendBtn = document.getElementById('sendBtn');
        
        // 更新发送按钮状态和图标
        if (loading) {
            sendBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
            sendBtn.title = 'AI正在回复中...';
        } else {
            sendBtn.innerHTML = '<i class="fas fa-paper-plane"></i>';
            sendBtn.title = '发送消息';
        }
        
        this.handleInputChange(); // 更新发送按钮状态
    }
    
    /**
     * 清空对话
     */
    clearChat() {
        if (confirm('确定要清空所有对话记录吗？')) {
            this.chatHistory = [];
            const messagesContainer = document.getElementById('messages');
            // 保留欢迎消息
            const welcomeMessage = messagesContainer.querySelector('.message');
            messagesContainer.innerHTML = '';
            if (welcomeMessage) {
                messagesContainer.appendChild(welcomeMessage);
            }
        }
    }
    
    /**
     * 加载配置信息
     */
    async loadConfig() {
        try {
            const response = await fetch('/api/config');
            const data = await response.json();
            
            if (data.success) {
                this.config = { ...this.config, ...data.config };
            }
        } catch (error) {
            console.error('Failed to load config:', error);
        }
    }
    
    /**
     * 加载可用模型
     */
    async loadModels() {
        try {
            const response = await fetch('/api/models');
            const data = await response.json();
            
            if (data.success) {
                this.populateModelSelect(data.models, data.current);
            }
        } catch (error) {
            console.error('Failed to load models:', error);
        }
    }
    
    /**
     * 填充模型选择框
     */
    populateModelSelect(models, currentModel) {
        const modelSelect = document.getElementById('modelSelect');
        modelSelect.innerHTML = '';
        
        models.forEach(model => {
            const option = document.createElement('option');
            option.value = model.id;
            option.textContent = `${model.name}${model.free ? ' (免费)' : ''}`;
            option.selected = model.id === currentModel;
            modelSelect.appendChild(option);
        });
    }
    
    /**
     * 更新界面显示
     */
    updateUI() {
        // 更新 API 密钥状态
        const apiKeyStatus = document.getElementById('apiKeyStatus');
        if (this.config.has_api_key) {
            apiKeyStatus.textContent = '✅ 已配置';
            apiKeyStatus.className = 'status-badge success';
        } else {
            apiKeyStatus.textContent = '❌ 未配置';
            apiKeyStatus.className = 'status-badge error';
        }
        
        // 更新模型信息
        const modelInfo = document.getElementById('modelInfo');
        modelInfo.textContent = `当前模型: ${this.getModelDisplayName(this.config.model)}`;
        
        // 更新配置表单
        document.getElementById('maxTokens').value = this.config.maxTokens;
        document.getElementById('temperature').value = this.config.temperature;
    }
    
    /**
     * 获取模型显示名称
     */
    getModelDisplayName(modelId) {
        const modelNames = {
            'anthropic/claude-3.5-sonnet': 'Claude 3.5 Sonnet',
            'openai/gpt-4o': 'GPT-4o',
            'openai/gpt-4o-mini': 'GPT-4o Mini',
            'meta-llama/llama-3.2-3b-instruct:free': 'Llama 3.2 3B (Free)',
            'meta-llama/llama-3.2-1b-instruct:free': 'Llama 3.2 1B (Free)'
        };
        return modelNames[modelId] || modelId;
    }
    
    /**
     * 显示配置模态框
     */
    showConfigModal() {
        document.getElementById('configModal').classList.add('show');
        document.body.style.overflow = 'hidden';
    }
    
    /**
     * 隐藏配置模态框
     */
    hideConfigModal() {
        document.getElementById('configModal').classList.remove('show');
        document.body.style.overflow = '';
    }
    
    /**
     * 保存配置
     */
    saveConfig() {
        // 获取表单值
        const modelSelect = document.getElementById('modelSelect');
        const maxTokens = document.getElementById('maxTokens');
        const temperature = document.getElementById('temperature');
        
        // 更新本地配置
        this.config.model = modelSelect.value;
        this.config.maxTokens = parseInt(maxTokens.value);
        this.config.temperature = parseFloat(temperature.value);
        
        // 更新界面
        this.updateUI();
        
        // 关闭模态框
        this.hideConfigModal();
        
        // 显示保存成功消息
        this.showSuccess('配置已保存（注意：模型和参数配置需要在服务器端的 .env 文件中修改）');
    }
    
    /**
     * 显示成功消息
     */
    showSuccess(message) {
        this.addMessage('assistant', `✅ ${message}`);
    }
}

// 当 DOM 加载完成后初始化应用
document.addEventListener('DOMContentLoaded', () => {
    window.chatApp = new ChatApp();
});

// 防止页面刷新时丢失输入内容
window.addEventListener('beforeunload', (event) => {
    const messageInput = document.getElementById('messageInput');
    if (messageInput && messageInput.value.trim()) {
        event.preventDefault();
        event.returnValue = '';
    }
});

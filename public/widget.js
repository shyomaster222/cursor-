(function() {
  'use strict';

  // Default configuration
  const defaultConfig = {
    storeId: 'axent-store',
    storeName: 'Axent Store',
    position: 'bottom-right',
    primaryColor: '#0ea5e9',
    accentColor: '#d946ef',
    greeting: "Hello! I'm your AI Shopping Advisor. How can I help you today?",
    placeholder: 'Ask me anything...',
    apiEndpoint: '/api/chat',
  };

  // Widget state
  let config = { ...defaultConfig };
  let isOpen = false;
  let messages = [];
  let sessionId = 'session-' + Date.now() + '-' + Math.random().toString(36).substr(2, 9);

  // Styles
  const styles = `
    .axent-advisor-widget * {
      box-sizing: border-box;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
    }

    .axent-advisor-button {
      position: fixed;
      bottom: 24px;
      z-index: 999999;
      width: 60px;
      height: 60px;
      border-radius: 50%;
      border: none;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
      transition: transform 0.2s, box-shadow 0.2s;
    }

    .axent-advisor-button:hover {
      transform: scale(1.05);
      box-shadow: 0 6px 25px rgba(0, 0, 0, 0.2);
    }

    .axent-advisor-button.bottom-right { right: 24px; }
    .axent-advisor-button.bottom-left { left: 24px; }

    .axent-advisor-button svg {
      width: 28px;
      height: 28px;
      fill: white;
    }

    .axent-advisor-window {
      position: fixed;
      bottom: 100px;
      z-index: 999999;
      width: 400px;
      max-width: calc(100vw - 32px);
      height: 600px;
      max-height: calc(100vh - 120px);
      border-radius: 16px;
      background: white;
      box-shadow: 0 10px 40px rgba(0, 0, 0, 0.15);
      display: flex;
      flex-direction: column;
      overflow: hidden;
      opacity: 0;
      transform: translateY(20px) scale(0.95);
      transition: opacity 0.3s, transform 0.3s;
      pointer-events: none;
    }

    .axent-advisor-window.open {
      opacity: 1;
      transform: translateY(0) scale(1);
      pointer-events: auto;
    }

    .axent-advisor-window.bottom-right { right: 24px; }
    .axent-advisor-window.bottom-left { left: 24px; }

    .axent-advisor-header {
      padding: 16px;
      color: white;
      display: flex;
      align-items: center;
      gap: 12px;
    }

    .axent-advisor-header-icon {
      width: 40px;
      height: 40px;
      border-radius: 50%;
      background: rgba(255, 255, 255, 0.2);
      display: flex;
      align-items: center;
      justify-content: center;
    }

    .axent-advisor-header-icon svg {
      width: 24px;
      height: 24px;
      fill: white;
    }

    .axent-advisor-header-text h3 {
      margin: 0;
      font-size: 16px;
      font-weight: 600;
    }

    .axent-advisor-header-text p {
      margin: 0;
      font-size: 12px;
      opacity: 0.8;
    }

    .axent-advisor-close {
      margin-left: auto;
      background: rgba(255, 255, 255, 0.2);
      border: none;
      width: 32px;
      height: 32px;
      border-radius: 8px;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      transition: background 0.2s;
    }

    .axent-advisor-close:hover {
      background: rgba(255, 255, 255, 0.3);
    }

    .axent-advisor-close svg {
      width: 20px;
      height: 20px;
      fill: white;
    }

    .axent-advisor-messages {
      flex: 1;
      overflow-y: auto;
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }

    .axent-advisor-message {
      display: flex;
      gap: 8px;
      max-width: 85%;
    }

    .axent-advisor-message.user {
      flex-direction: row-reverse;
      margin-left: auto;
    }

    .axent-advisor-message-avatar {
      width: 32px;
      height: 32px;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }

    .axent-advisor-message-avatar svg {
      width: 16px;
      height: 16px;
      fill: white;
    }

    .axent-advisor-message-content {
      padding: 12px 16px;
      border-radius: 16px;
      font-size: 14px;
      line-height: 1.5;
    }

    .axent-advisor-message.user .axent-advisor-message-content {
      background: linear-gradient(135deg, var(--primary-color), var(--primary-color-dark));
      color: white;
      border-bottom-right-radius: 4px;
    }

    .axent-advisor-message.assistant .axent-advisor-message-content {
      background: #f1f5f9;
      color: #334155;
      border-bottom-left-radius: 4px;
    }

    .axent-advisor-typing {
      display: flex;
      gap: 4px;
      padding: 8px 0;
    }

    .axent-advisor-typing span {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: #94a3b8;
      animation: typing 1.4s infinite ease-in-out;
    }

    .axent-advisor-typing span:nth-child(1) { animation-delay: 0s; }
    .axent-advisor-typing span:nth-child(2) { animation-delay: 0.2s; }
    .axent-advisor-typing span:nth-child(3) { animation-delay: 0.4s; }

    @keyframes typing {
      0%, 60%, 100% { transform: translateY(0); opacity: 0.4; }
      30% { transform: translateY(-4px); opacity: 1; }
    }

    .axent-advisor-quick-replies {
      padding: 8px 16px;
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }

    .axent-advisor-quick-reply {
      padding: 8px 16px;
      border-radius: 20px;
      border: 1px solid #e2e8f0;
      background: white;
      font-size: 13px;
      color: #475569;
      cursor: pointer;
      transition: all 0.2s;
    }

    .axent-advisor-quick-reply:hover {
      border-color: var(--primary-color);
      color: var(--primary-color);
      background: #f0f9ff;
    }

    .axent-advisor-input-container {
      padding: 16px;
      border-top: 1px solid #e2e8f0;
      display: flex;
      gap: 8px;
    }

    .axent-advisor-input {
      flex: 1;
      padding: 12px 16px;
      border: 1px solid #e2e8f0;
      border-radius: 12px;
      font-size: 14px;
      outline: none;
      transition: border-color 0.2s;
    }

    .axent-advisor-input:focus {
      border-color: var(--primary-color);
    }

    .axent-advisor-send {
      width: 44px;
      height: 44px;
      border-radius: 12px;
      border: none;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      transition: all 0.2s;
    }

    .axent-advisor-send:disabled {
      background: #e2e8f0;
      cursor: not-allowed;
    }

    .axent-advisor-send svg {
      width: 20px;
      height: 20px;
      fill: white;
    }

    @media (max-width: 480px) {
      .axent-advisor-window {
        width: calc(100vw - 16px);
        height: calc(100vh - 100px);
        bottom: 80px;
        right: 8px !important;
        left: 8px !important;
        border-radius: 12px;
      }
    }
  `;

  // SVG Icons
  const icons = {
    chat: '<svg viewBox="0 0 24 24"><path d="M20 2H4c-1.1 0-2 .9-2 2v18l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm0 14H6l-2 2V4h16v12z"/></svg>',
    close: '<svg viewBox="0 0 24 24"><path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/></svg>',
    send: '<svg viewBox="0 0 24 24"><path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/></svg>',
    bot: '<svg viewBox="0 0 24 24"><path d="M12 2a2 2 0 0 1 2 2c0 .74-.4 1.39-1 1.73V7h1a7 7 0 0 1 7 7h1a1 1 0 0 1 1 1v3a1 1 0 0 1-1 1h-1v1a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-1H2a1 1 0 0 1-1-1v-3a1 1 0 0 1 1-1h1a7 7 0 0 1 7-7h1V5.73c-.6-.34-1-.99-1-1.73a2 2 0 0 1 2-2M7.5 13A2.5 2.5 0 0 0 5 15.5 2.5 2.5 0 0 0 7.5 18a2.5 2.5 0 0 0 2.5-2.5A2.5 2.5 0 0 0 7.5 13m9 0a2.5 2.5 0 0 0-2.5 2.5 2.5 2.5 0 0 0 2.5 2.5 2.5 2.5 0 0 0 2.5-2.5 2.5 2.5 0 0 0-2.5-2.5z"/></svg>',
    user: '<svg viewBox="0 0 24 24"><path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z"/></svg>',
    sparkles: '<svg viewBox="0 0 24 24"><path d="M12 3L13.5 8.5L19 10L13.5 11.5L12 17L10.5 11.5L5 10L10.5 8.5L12 3Z"/></svg>',
  };

  // Quick replies
  const quickReplies = [
    "What's trending?",
    "Show me deals",
    "Find a gift",
    "Help with order"
  ];

  // Create widget
  function createWidget() {
    // Add styles
    const styleEl = document.createElement('style');
    styleEl.textContent = styles;
    document.head.appendChild(styleEl);

    // Create container
    const container = document.createElement('div');
    container.className = 'axent-advisor-widget';
    container.innerHTML = `
      <button class="axent-advisor-button ${config.position}" style="background: linear-gradient(135deg, ${config.primaryColor}, ${config.accentColor});">
        ${icons.chat}
      </button>
      <div class="axent-advisor-window ${config.position}" style="--primary-color: ${config.primaryColor}; --primary-color-dark: ${darkenColor(config.primaryColor, 20)};">
        <div class="axent-advisor-header" style="background: linear-gradient(135deg, ${config.primaryColor}, ${config.accentColor});">
          <div class="axent-advisor-header-icon">${icons.sparkles}</div>
          <div class="axent-advisor-header-text">
            <h3>AI Shopping Advisor</h3>
            <p>Powered by Claude</p>
          </div>
          <button class="axent-advisor-close">${icons.close}</button>
        </div>
        <div class="axent-advisor-messages"></div>
        <div class="axent-advisor-quick-replies"></div>
        <div class="axent-advisor-input-container">
          <input type="text" class="axent-advisor-input" placeholder="${config.placeholder}">
          <button class="axent-advisor-send" style="background: ${config.primaryColor};">${icons.send}</button>
        </div>
      </div>
    `;
    document.body.appendChild(container);

    // Get elements
    const button = container.querySelector('.axent-advisor-button');
    const window = container.querySelector('.axent-advisor-window');
    const closeBtn = container.querySelector('.axent-advisor-close');
    const messagesEl = container.querySelector('.axent-advisor-messages');
    const quickRepliesEl = container.querySelector('.axent-advisor-quick-replies');
    const input = container.querySelector('.axent-advisor-input');
    const sendBtn = container.querySelector('.axent-advisor-send');

    // Toggle chat
    function toggleChat() {
      isOpen = !isOpen;
      window.classList.toggle('open', isOpen);
      button.style.display = isOpen ? 'none' : 'flex';

      if (isOpen && messages.length === 0) {
        addMessage('assistant', config.greeting);
        renderQuickReplies();
      }
    }

    // Add message to UI
    function addMessage(role, content) {
      messages.push({ role, content, timestamp: new Date() });

      const messageEl = document.createElement('div');
      messageEl.className = `axent-advisor-message ${role}`;

      const avatarColor = role === 'user' ? config.primaryColor : config.accentColor;
      const avatarIcon = role === 'user' ? icons.user : icons.bot;

      messageEl.innerHTML = `
        <div class="axent-advisor-message-avatar" style="background: ${avatarColor};">
          ${avatarIcon}
        </div>
        <div class="axent-advisor-message-content">${content}</div>
      `;

      messagesEl.appendChild(messageEl);
      messagesEl.scrollTop = messagesEl.scrollHeight;
    }

    // Add typing indicator
    function addTyping() {
      const typingEl = document.createElement('div');
      typingEl.className = 'axent-advisor-message assistant';
      typingEl.id = 'typing-indicator';
      typingEl.innerHTML = `
        <div class="axent-advisor-message-avatar" style="background: ${config.accentColor};">
          ${icons.bot}
        </div>
        <div class="axent-advisor-message-content">
          <div class="axent-advisor-typing">
            <span></span><span></span><span></span>
          </div>
        </div>
      `;
      messagesEl.appendChild(typingEl);
      messagesEl.scrollTop = messagesEl.scrollHeight;
    }

    // Remove typing indicator
    function removeTyping() {
      const typingEl = document.getElementById('typing-indicator');
      if (typingEl) typingEl.remove();
    }

    // Render quick replies
    function renderQuickReplies() {
      quickRepliesEl.innerHTML = quickReplies.map(text =>
        `<button class="axent-advisor-quick-reply">${text}</button>`
      ).join('');

      quickRepliesEl.querySelectorAll('button').forEach(btn => {
        btn.addEventListener('click', () => sendMessage(btn.textContent));
      });
    }

    // Hide quick replies
    function hideQuickReplies() {
      quickRepliesEl.innerHTML = '';
    }

    // Send message
    async function sendMessage(content) {
      if (!content.trim()) return;

      hideQuickReplies();
      addMessage('user', content);
      input.value = '';
      addTyping();

      try {
        const apiMessages = messages.map(m => ({ role: m.role, content: m.content }));

        const response = await fetch(config.apiEndpoint, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            messages: apiMessages,
            sessionId: sessionId,
            context: {}
          })
        });

        const data = await response.json();
        removeTyping();

        if (data.success && data.data) {
          addMessage('assistant', data.data.message);
        } else {
          addMessage('assistant', "I'm sorry, I encountered an error. Please try again.");
        }
      } catch (error) {
        console.error('Chat error:', error);
        removeTyping();
        addMessage('assistant', "I'm having trouble connecting. Please try again.");
      }
    }

    // Event listeners
    button.addEventListener('click', toggleChat);
    closeBtn.addEventListener('click', toggleChat);
    sendBtn.addEventListener('click', () => sendMessage(input.value));
    input.addEventListener('keypress', (e) => {
      if (e.key === 'Enter') sendMessage(input.value);
    });
  }

  // Helper: Darken color
  function darkenColor(hex, percent) {
    const num = parseInt(hex.replace('#', ''), 16);
    const amt = Math.round(2.55 * percent);
    const R = Math.max(0, (num >> 16) - amt);
    const G = Math.max(0, (num >> 8 & 0x00FF) - amt);
    const B = Math.max(0, (num & 0x0000FF) - amt);
    return '#' + (0x1000000 + R * 0x10000 + G * 0x100 + B).toString(16).slice(1);
  }

  // Initialize
  function init(userConfig = {}) {
    config = { ...defaultConfig, ...userConfig };

    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', createWidget);
    } else {
      createWidget();
    }
  }

  // Expose to global
  window.AxentAdvisor = {
    init,
    open: () => { isOpen = false; document.querySelector('.axent-advisor-button')?.click(); },
    close: () => { isOpen = true; document.querySelector('.axent-advisor-close')?.click(); },
  };
})();

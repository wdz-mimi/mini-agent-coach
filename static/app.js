document.addEventListener('DOMContentLoaded', () => {
    const chatForm = document.getElementById('chat-form');
    const userInput = document.getElementById('user-input');
    const chatMessages = document.getElementById('chat-messages');
    const resetBtn = document.getElementById('reset-btn');
    const sendBtn = document.getElementById('send-btn');

    // Retrieve conversation_id and past messages from localStorage if they exist
    let conversationId = localStorage.getItem('agent_architect_conversation_id') || null;
    let messageHistory = JSON.parse(localStorage.getItem('agent_architect_message_history')) || [];

    // Helper: Render past messages on reload
    if (messageHistory.length > 0) {
        // Clear default welcome message if there is history
        chatMessages.innerHTML = '';
        messageHistory.forEach(msg => {
            appendMessage(msg.sender, msg.text, false);
        });
    }

    // Event: Form Submission
    chatForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const message = userInput.value.trim();
        if (!message) return;

        // Add user message to UI & history
        appendMessage('user', message);
        userInput.value = '';
        userInput.focus();

        // Show typing indicator
        const typingIndicator = showTypingIndicator();

        try {
            // Disable inputs while waiting
            toggleInputs(false);

            // Send request to API
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    message: message,
                    conversation_id: conversationId
                })
            });

            if (!response.ok) {
                const errData = await response.json();
                throw new Error(errData.detail || 'Failed to get response');
            }

            const data = await response.json();
            
            // Remove typing indicator
            typingIndicator.remove();

            // Save conversation ID and agent response
            conversationId = data.conversation_id;
            localStorage.setItem('agent_architect_conversation_id', conversationId);
            
            appendMessage('agent', data.response);

        } catch (error) {
            typingIndicator.remove();
            appendMessage('agent', `⚠️ Error: ${error.message}. Please verify that the API server is running and your API key is correctly configured in the .env file.`);
            console.error('Chat Error:', error);
        } finally {
            toggleInputs(true);
        }
    });

    // Event: Reset Conversation
    resetBtn.addEventListener('click', () => {
        if (confirm('Are you sure you want to reset this coaching session? All history will be cleared.')) {
            localStorage.removeItem('agent_architect_conversation_id');
            localStorage.removeItem('agent_architect_message_history');
            conversationId = null;
            messageHistory = [];
            
            // Clear message UI and restore system welcome message
            chatMessages.innerHTML = `
                <div class="message system-message">
                    <div class="message-content">
                        <p><strong>Welcome to Agent Architect!</strong></p>
                        <p>I am your coach. Let's design your first AI Agent MVP together. Tell me, what repetitive task frustrates you or what are you trying to accomplish?</p>
                    </div>
                </div>
            `;
        }
    });

    // Function: Append message to UI
    function appendMessage(sender, text, save = true) {
        const messageDiv = document.createElement('div');
        messageDiv.classList.add('message', `${sender}-message`);
        
        const contentDiv = document.createElement('div');
        contentDiv.classList.add('message-content');
        contentDiv.innerHTML = formatMarkdown(text);
        
        messageDiv.appendChild(contentDiv);
        chatMessages.appendChild(messageDiv);
        
        // Scroll to bottom
        chatMessages.scrollTop = chatMessages.scrollHeight;

        // Save to local history
        if (save) {
            messageHistory.push({ sender, text });
            localStorage.setItem('agent_architect_message_history', JSON.stringify(messageHistory));
        }
    }

    // Function: Show Typing Indicator
    function showTypingIndicator() {
        const indicator = document.createElement('div');
        indicator.classList.add('typing-indicator', 'agent-message');
        indicator.innerHTML = `
            <div class="typing-dot"></div>
            <div class="typing-dot"></div>
            <div class="typing-dot"></div>
        `;
        chatMessages.appendChild(indicator);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        return indicator;
    }

    // Function: Enable/Disable UI Inputs
    function toggleInputs(enabled) {
        userInput.disabled = !enabled;
        sendBtn.disabled = !enabled;
    }

    function formatMarkdown(text) {
        // Escape HTML
        let escaped = text
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;');

        // Handle triple backtick code blocks first
        let codeBlocks = [];
        escaped = escaped.replace(/```([\s\S]*?)```/g, (match, p1) => {
            codeBlocks.push(p1.trim());
            return `__CODE_BLOCK_${codeBlocks.length - 1}__`;
        });

        let lines = escaped.split('\n');
        let htmlLines = [];
        let inList = false;

        for (let line of lines) {
            let trimmed = line.trim();

            // Handle code block placeholders
            if (trimmed.startsWith('__CODE_BLOCK_') && trimmed.endsWith('__')) {
                if (inList) {
                    htmlLines.push('</ul>');
                    inList = false;
                }
                let index = parseInt(trimmed.substring(13, trimmed.length - 2));
                htmlLines.push(`<pre><code>${codeBlocks[index]}</code></pre>`);
                continue;
            }

            // Inline code: `code`
            line = line.replace(/`([^`]+)`/g, '<code>$1</code>');

            // Bold: **bold**
            line = line.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
            line = line.replace(/__([^_]+)__/g, '<strong>$1</strong>');

            // Headers
            if (trimmed.startsWith('### ')) {
                if (inList) {
                    htmlLines.push('</ul>');
                    inList = false;
                }
                htmlLines.push(`<h3>${line.substring(4)}</h3>`);
            } else if (trimmed.startsWith('## ')) {
                if (inList) {
                    htmlLines.push('</ul>');
                    inList = false;
                }
                htmlLines.push(`<h2>${line.substring(3)}</h2>`);
            } else if (trimmed.startsWith('# ')) {
                if (inList) {
                    htmlLines.push('</ul>');
                    inList = false;
                }
                htmlLines.push(`<h1>${line.substring(2)}</h1>`);
            }
            // Bullet list items
            else if (trimmed.startsWith('* ') || trimmed.startsWith('- ')) {
                if (!inList) {
                    htmlLines.push('<ul>');
                    inList = true;
                }
                let content = line.substring(line.indexOf('*') !== -1 ? line.indexOf('*') + 1 : line.indexOf('-') + 1).trim();
                htmlLines.push(`<li>${content}</li>`);
            }
            // Empty line
            else if (trimmed === '') {
                if (inList) {
                    htmlLines.push('</ul>');
                    inList = false;
                }
            }
            // Normal paragraph text
            else {
                if (inList) {
                    htmlLines.push('</ul>');
                    inList = false;
                }
                htmlLines.push(`<p>${line}</p>`);
            }
        }

        if (inList) {
            htmlLines.push('</ul>');
        }

        return htmlLines.join('\n');
    }
});

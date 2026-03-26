document.addEventListener('DOMContentLoaded', () => {
    const chatMessages = document.getElementById('chat-messages');
    const chatInput = document.getElementById('chat-input');
    const sendBtn = document.getElementById('send-btn');
    const pdfUpload = document.getElementById('pdf-upload');
    const uploadStatus = document.getElementById('upload-status');
    const newChatBtn = document.getElementById('new-chat-btn');
    const threadList = document.getElementById('thread-list');

    // UI dynamic elements
    const heroSection = document.getElementById('hero-section');
    const animationContainer = document.querySelector('.animation-container');
    const aiCore = document.getElementById('ai-core');

    // Chat state
    let currentThreadId = 'mindspark-' + Math.random().toString(36).substr(2, 9);
    let isGenerating = false;

    // Load available threads on startup
    loadThreads();

    // Auto-scaling textarea logic
    chatInput.addEventListener('input', function () {
        this.style.height = 'auto'; // Reset height
        this.style.height = (this.scrollHeight) + 'px'; // Set to content height

        // Enforce auto-scroll when hitting CSS max-height constraint
        const computedStyle = window.getComputedStyle(this);
        const maxHeight = parseFloat(computedStyle.maxHeight) || 150;

        if (this.scrollHeight >= maxHeight) {
            this.style.height = maxHeight + 'px';
            this.style.overflowY = 'auto';
            this.scrollTop = this.scrollHeight;
        } else {
            this.style.overflowY = 'hidden';
        }

        // Trigger listening animation
        if (this.value.trim().length > 0) {
            if (aiCore) aiCore.classList.add('listening');
        } else {
            if (aiCore) aiCore.classList.remove('listening');
            this.style.height = 'auto'; // Reset when empty
        }
    });

    // Auto-scroll observer to guarantee smooth sliding of conversation
    const observer = new MutationObserver(() => {
        chatMessages.scrollTo({
            top: chatMessages.scrollHeight,
            behavior: 'smooth'
        });
    });
    observer.observe(chatMessages, { childList: true, subtree: true, characterData: true });

    async function loadThreads() {
        try {
            const res = await fetch('/threads');
            const data = await res.json();
            threadList.innerHTML = '';
            data.threads.forEach(t => {
                const div = document.createElement('div');
                div.className = 'thread-item';
                if (t === currentThreadId) div.classList.add('active');
                div.innerText = t.substring(0, 20) + '...';
                div.onclick = () => loadHistory(t);
                div.dataset.id = t;
                threadList.appendChild(div);
            });
        } catch (e) { console.error('Error loading threads:', e); }
    }

    async function loadHistory(id) {
        if (isGenerating) return;
        currentThreadId = id;
        chatMessages.innerHTML = '';
        uploadStatus.innerText = '';
        chatInput.value = '';
        chatInput.style.height = 'auto';
        if (aiCore) aiCore.classList.remove('listening');

        // Hide hero when loading history
        if (heroSection) heroSection.style.display = 'none';
        if (animationContainer) {
            animationContainer.style.height = '10vh';
            if (aiCore) {
                aiCore.style.transform = 'scale(0.3)';
            }
        }

        // Update active class
        document.querySelectorAll('.thread-item').forEach(el => {
            el.classList.toggle('active', el.dataset.id === id);
        });

        try {
            const res = await fetch(`/history/${id}`);
            const data = await res.json();
            if (data.messages && data.messages.length > 0) {
                data.messages.forEach(m => addMessage(m.content, m.role));
            } else {
                addMessage("This thread is empty. How can I help?", 'ai');
            }
        } catch (e) { console.error('Error loading history:', e); }
    }

    newChatBtn.addEventListener('click', () => {
        if (isGenerating) return;
        currentThreadId = 'mindspark-' + Math.random().toString(36).substr(2, 9);
        chatMessages.innerHTML = '';
        uploadStatus.innerText = '';
        chatInput.value = '';
        chatInput.style.height = 'auto';
        if (aiCore) aiCore.classList.remove('listening');

        document.querySelectorAll('.thread-item').forEach(el => el.classList.remove('active'));

        // Show hero again
        if (heroSection) heroSection.style.display = 'flex';
        if (animationContainer) {
            animationContainer.style.height = '35vh';
            if (aiCore) {
                aiCore.style.transform = 'scale(1)';
            }
        }
    });

    function addMessage(text, role) {
        if (!text) return;
        const msgDiv = document.createElement('div');
        msgDiv.classList.add('message');
        msgDiv.classList.add(role === 'user' ? 'msg-user' : role === 'tool' ? 'msg-tool' : 'msg-ai');

        if (role === 'tool') {
            msgDiv.innerHTML = `<i class="ph ph-spinner"></i> Using ${text}...`;
        } else {
            msgDiv.innerText = text;
        }

        chatMessages.appendChild(msgDiv);
        return msgDiv;
    }

    async function handleSend() {
        const text = chatInput.value.trim();
        if (!text || isGenerating) return;

        if (aiCore) aiCore.classList.remove('listening');

        // Hide Hero on first message
        if (heroSection && heroSection.style.display !== 'none') {
            heroSection.style.display = 'none';
            if (animationContainer) {
                animationContainer.style.height = '10vh';
                if (aiCore) {
                    aiCore.style.transform = 'scale(0.3)';
                }
                animationContainer.style.transition = 'height 0.5s ease';
            }
        }

        addMessage(text, 'user');
        chatInput.value = '';
        chatInput.style.height = 'auto';
        isGenerating = true;

        let currentAiMessage = null;
        let activeToolMsg = null;

        const eventSource = new EventSource(`/chat_stream?message=${encodeURIComponent(text)}&thread_id=${encodeURIComponent(currentThreadId)}`);

        eventSource.onmessage = (event) => {
            const data = JSON.parse(event.data);

            if (data.type === 'tool') {
                activeToolMsg = addMessage(data.name, 'tool');
            } else if (data.type === 'message') {
                if (activeToolMsg) {
                    activeToolMsg.remove();
                    activeToolMsg = null;
                }

                if (!currentAiMessage) {
                    currentAiMessage = addMessage(data.content, 'ai');
                } else {
                    currentAiMessage.innerText += data.content;
                }
            } else if (data.type === 'end') {
                eventSource.close();
                isGenerating = false;
                if (activeToolMsg) activeToolMsg.remove();
                loadThreads();
            }
        };

        eventSource.onerror = (err) => {
            console.error("EventSource failed:", err);
            eventSource.close();
            isGenerating = false;
            addMessage("An error occurred processing your request.", 'msg-ai');
        };
    }

    sendBtn.addEventListener('click', handleSend);
    chatInput.addEventListener('keydown', (e) => {
        // Submit on Enter without Shift
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSend();
        }
    });

    pdfUpload.addEventListener('change', async (e) => {
        const file = e.target.files[0];
        if (!file) return;

        const formData = new FormData();
        formData.append('file', file);
        formData.append('thread_id', currentThreadId);

        uploadStatus.innerText = 'Analyzing document...';
        uploadStatus.style.color = 'var(--text-muted)';

        try {
            const response = await fetch('/upload_pdf', {
                method: 'POST',
                body: formData
            });
            const result = await response.json();

            if (response.ok) {
                uploadStatus.innerText = `✅ Attached: ${file.name} (${result.summary.documents} pages included context)`;
                uploadStatus.style.color = 'var(--accent-cyan)';
            } else {
                uploadStatus.innerText = `❌ Error: ${result.detail}`;
                uploadStatus.style.color = '#ff6b6b';
            }
        } catch (err) {
            uploadStatus.innerText = '❌ Failed to upload';
            uploadStatus.style.color = '#ff6b6b';
        }
    });

});

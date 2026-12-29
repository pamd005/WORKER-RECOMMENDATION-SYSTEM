(function () {
    var toggleBtn = document.getElementById('wrsChatToggle');
    var chatWin = document.getElementById('wrsChatWindow');
    var closeBtn = document.getElementById('wrsChatClose');
    var clearBtn = document.getElementById('wrsChatClear');
    var messagesEl = document.getElementById('wrsChatMessages');
    var formEl = document.getElementById('wrsChatForm');
    var inputEl = document.getElementById('wrsChatInput');
    var chips = document.querySelectorAll('.wrs-chat-chip');

    if (!toggleBtn || !chatWin || !messagesEl || !formEl || !inputEl) return;

    var chatContext = {};
    var welcomeText = 'Hi! Ask me to find a worker by skill, problem, or city (e.g. "my tap is leaking in Pune" or "electrician in Kolhapur").';

    function appendMessage(text, sender, workers, link) {
        var bubble = document.createElement('div');
        bubble.className = 'wrs-chat-msg ' + sender;

        var p = document.createElement('div');
        p.textContent = text;
        bubble.appendChild(p);

        if (Array.isArray(workers) && workers.length > 0) {
            workers.forEach(function (w) {
                var card = document.createElement('div');
                card.className = 'wrs-chat-worker-card';

                var title = document.createElement('div');
                title.className = 'wrs-chat-worker-name';
                title.textContent = w.name;
                card.appendChild(title);

                var meta = document.createElement('div');
                meta.className = 'wrs-chat-worker-meta';
                meta.textContent = w.category + ' • ' + w.location + ' • ' + w.experience + ' yrs exp';
                card.appendChild(meta);

                var callLink = document.createElement('a');
                callLink.className = 'wrs-chat-call-btn';
                callLink.href = 'tel:' + w.mobile;
                callLink.textContent = 'Call ' + w.mobile;
                card.appendChild(callLink);

                bubble.appendChild(card);
            });
        }

        if (link) {
            var a = document.createElement('a');
            a.href = link;
            a.className = 'wrs-chat-page-link';
            a.textContent = 'View full page →';
            bubble.appendChild(a);
        }

        messagesEl.appendChild(bubble);
        messagesEl.scrollTop = messagesEl.scrollHeight;
        return bubble;
    }

    function sendMessage(text) {
        var trimmed = (text || '').trim();
        if (!trimmed) return;

        appendMessage(trimmed, 'user');
        inputEl.value = '';
        var typingBubble = appendMessage('Searching...', 'bot');

        fetch('chatbot.php', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: trimmed, context: chatContext })
        })
            .then(function (res) { return res.json(); })
            .then(function (data) {
                if (typingBubble && typingBubble.parentNode) {
                    typingBubble.parentNode.removeChild(typingBubble);
                }
                if (data.context && typeof data.context === 'object') {
                    chatContext = data.context;
                }
                appendMessage(data.reply || 'Sorry, something went wrong.', 'bot', data.workers, data.link);
            })
            .catch(function () {
                if (typingBubble && typingBubble.parentNode) {
                    typingBubble.parentNode.removeChild(typingBubble);
                }
                appendMessage('Unable to reach the assistant right now.', 'bot');
            });
    }

    toggleBtn.addEventListener('click', function () {
        chatWin.classList.toggle('open');
        if (chatWin.classList.contains('open')) {
            inputEl.focus();
        }
    });

    closeBtn.addEventListener('click', function () {
        chatWin.classList.remove('open');
    });

    if (clearBtn) {
        clearBtn.addEventListener('click', function () {
            chatContext = {};
            messagesEl.innerHTML = '';
            appendMessage(welcomeText, 'bot');
        });
    }

    formEl.addEventListener('submit', function (e) {
        e.preventDefault();
        sendMessage(inputEl.value);
    });

    chips.forEach(function (chip) {
        chip.addEventListener('click', function () {
            sendMessage(chip.getAttribute('data-q'));
        });
    });
})();

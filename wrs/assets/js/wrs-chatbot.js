(function () {
    var toggleBtn = document.getElementById('wrsChatToggle');
    var chatWin = document.getElementById('wrsChatWindow');
    var closeBtn = document.getElementById('wrsChatClose');
    var messagesEl = document.getElementById('wrsChatMessages');
    var formEl = document.getElementById('wrsChatForm');
    var inputEl = document.getElementById('wrsChatInput');
    var chips = document.querySelectorAll('.wrs-chat-chip');

    if (!toggleBtn || !chatWin || !messagesEl || !formEl || !inputEl) return;

    function appendMessage(text, sender, workers, link) {
        var bubble = document.createElement('div');
        bubble.className = 'wrs-chat-msg ' + sender;

        var p = document.createElement('div');
        p.textContent = text;
        bubble.appendChild(p);

        if (Array.isArray(workers) && workers.length > 0) {
            workers.forEach(function (w) {
                var item = document.createElement('div');
                item.className = 'wrs-chat-worker-item';
                item.textContent = w.name + ' (' + w.category + ', ' + w.location + ') - ' + w.mobile + ' [' + w.experience + ' yrs]';
                bubble.appendChild(item);
            });
        }

        if (link) {
            var a = document.createElement('a');
            a.href = link;
            a.textContent = 'View full page →';
            a.style.display = 'inline-block';
            a.style.marginTop = '8px';
            a.style.color = '#ff6015';
            a.style.fontWeight = '600';
            bubble.appendChild(a);
        }

        messagesEl.appendChild(bubble);
        messagesEl.scrollTop = messagesEl.scrollHeight;
    }

    function sendMessage(text) {
        var trimmed = (text || '').trim();
        if (!trimmed) return;

        appendMessage(trimmed, 'user');
        inputEl.value = '';

        fetch('chatbot.php', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: trimmed })
        })
            .then(function (res) { return res.json(); })
            .then(function (data) {
                appendMessage(data.reply || 'Sorry, something went wrong.', 'bot', data.workers, data.link);
            })
            .catch(function () {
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

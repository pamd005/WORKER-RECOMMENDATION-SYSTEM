(function () {
    var STORAGE_KEY = 'wrs_demo_db_v1';
    var SESSION_KEY = 'wrs_demo_session_worker_id';

    var SEED_DATA = {
        categories: [
            { category_id: 1, category_name: 'Electrician' },
            { category_id: 2, category_name: 'Plumber' },
            { category_id: 3, category_name: 'Carpenter' },
            { category_id: 4, category_name: 'Housekeeper' },
            { category_id: 5, category_name: 'Painter' },
            { category_id: 6, category_name: 'Mechanic' }
        ],
        locations: [
            { location_id: 1, location_name: 'Kolhapur' },
            { location_id: 2, location_name: 'Pune' },
            { location_id: 3, location_name: 'Mumbai' },
            { location_id: 4, location_name: 'Sangli' },
            { location_id: 5, location_name: 'Satara' }
        ],
        workers: [
            { worker_id: 1, name: 'Rajesh Patil', mobile: '9876543210', password: 'password', age: 32, gender: 'Male', address: 'Rajarampuri 4th Lane, Kolhapur', work_category_id: 1, location_id: 1, work_experience: 7 },
            { worker_id: 2, name: 'Suresh Kulkarni', mobile: '9876543211', password: 'password', age: 29, gender: 'Male', address: 'Kothrud, Pune', work_category_id: 2, location_id: 2, work_experience: 5 },
            { worker_id: 3, name: 'Anita Deshmukh', mobile: '9876543212', password: 'password', age: 35, gender: 'Female', address: 'Dadar West, Mumbai', work_category_id: 4, location_id: 3, work_experience: 8 },
            { worker_id: 4, name: 'Vikram Jadhav', mobile: '9876543213', password: 'password', age: 27, gender: 'Male', address: 'Shahupuri, Kolhapur', work_category_id: 3, location_id: 1, work_experience: 4 }
        ]
    };

    function loadDB() {
        try {
            var raw = localStorage.getItem(STORAGE_KEY);
            if (raw) return JSON.parse(raw);
        } catch (e) {}
        var copy = JSON.parse(JSON.stringify(SEED_DATA));
        saveDB(copy);
        return copy;
    }

    function saveDB(db) {
        try {
            localStorage.setItem(STORAGE_KEY, JSON.stringify(db));
        } catch (e) {}
    }

    function esc(v) {
        return String(v == null ? '' : v)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#39;');
    }

    function levenshtein(a, b) {
        var m = a.length, n = b.length;
        var dp = Array.from({ length: m + 1 }, function () { return new Array(n + 1).fill(0); });
        for (var i = 0; i <= m; i++) dp[i][0] = i;
        for (var j = 0; j <= n; j++) dp[0][j] = j;
        for (var i = 1; i <= m; i++) {
            for (var j = 1; j <= n; j++) {
                var cost = a[i - 1] === b[j - 1] ? 0 : 1;
                dp[i][j] = Math.min(dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + cost);
            }
        }
        return dp[m][n];
    }

    var SYNONYMS = {
        electrician: ['electric', 'electrition', 'wiring', 'wire', 'light', 'fan', 'switch', 'power', 'fuse', 'ac'],
        plumber: ['plumb', 'plumer', 'pipe', 'tap', 'leak', 'water', 'sink', 'bathroom', 'toilet', 'drain'],
        carpenter: ['carpent', 'wood', 'furniture', 'door', 'window', 'table', 'chair', 'cupboard', 'cabinet'],
        housekeeper: ['housekeep', 'clean', 'maid', 'servant', 'sweep', 'mop', 'wash', 'domestic', 'helper'],
        painter: ['paint', 'wall', 'whitewash', 'color', 'colour', 'brush'],
        mechanic: ['mechan', 'car', 'bike', 'vehicle', 'engine', 'garage', 'puncture', 'scooter', 'repair']
    };

    function matchFuzzy(items, key, lower, words, useSyn) {
        for (var i = 0; i < items.length; i++) {
            var nameLower = items[i][key].toLowerCase();
            if (lower.indexOf(nameLower) !== -1) return items[i];
            if (useSyn && SYNONYMS[nameLower]) {
                for (var s = 0; s < SYNONYMS[nameLower].length; s++) {
                    if (lower.indexOf(SYNONYMS[nameLower][s]) !== -1) return items[i];
                }
            }
        }
        for (var i = 0; i < items.length; i++) {
            var nameLower = items[i][key].toLowerCase();
            for (var w = 0; w < words.length; w++) {
                if (words[w].length >= 4 && levenshtein(words[w], nameLower) <= 2) return items[i];
            }
        }
        return null;
    }

    window.WRS_DEMO = {
        esc: esc,
        getCategories: function () { return loadDB().categories; },
        getLocations: function () { return loadDB().locations; },
        getWorkers: function (catId, locId) {
            var db = loadDB();
            var locMap = {};
            var catMap = {};
            db.locations.forEach(function (l) { locMap[l.location_id] = l.location_name; });
            db.categories.forEach(function (c) { catMap[c.category_id] = c.category_name; });

            return db.workers
                .filter(function (w) {
                    if (catId && Number(w.work_category_id) !== Number(catId)) return false;
                    if (locId && Number(w.location_id) !== Number(locId)) return false;
                    return true;
                })
                .sort(function (a, b) { return (b.work_experience || 0) - (a.work_experience || 0); })
                .map(function (w) {
                    return Object.assign({}, w, {
                        lname: locMap[w.location_id] || 'N/A',
                        cname: catMap[w.work_category_id] || 'Worker'
                    });
                });
        },
        currentWorkerId: function () {
            var v = localStorage.getItem(SESSION_KEY);
            return v ? Number(v) : null;
        },
        currentWorker: function () {
            var id = this.currentWorkerId();
            if (!id) return null;
            return loadDB().workers.find(function (w) { return Number(w.worker_id) === id; }) || null;
        },
        login: function (mobile, password) {
            var db = loadDB();
            var found = db.workers.find(function (w) {
                return w.mobile === String(mobile).trim() && w.password === password;
            });
            if (!found) return false;
            localStorage.setItem(SESSION_KEY, String(found.worker_id));
            return true;
        },
        register: function (name, mobile, password) {
            var db = loadDB();
            mobile = String(mobile).trim();
            name = String(name).trim();
            if (!name || !/^[0-9]{10,15}$/.test(mobile) || String(password).length < 6) {
                return { ok: false, reason: 'invalid' };
            }
            if (db.workers.some(function (w) { return w.mobile === mobile; })) {
                return { ok: false, reason: 'exists' };
            }
            var nextId = db.workers.reduce(function (m, w) { return Math.max(m, Number(w.worker_id)); }, 0) + 1;
            db.workers.push({
                worker_id: nextId,
                name: name,
                mobile: mobile,
                password: password,
                age: '',
                gender: '',
                address: '',
                work_category_id: 1,
                location_id: 1,
                work_experience: 0
            });
            saveDB(db);
            return { ok: true };
        },
        updateProfile: function (fields) {
            var id = this.currentWorkerId();
            if (!id) return false;
            var db = loadDB();
            var idx = db.workers.findIndex(function (w) { return Number(w.worker_id) === id; });
            if (idx === -1) return false;
            db.workers[idx] = Object.assign({}, db.workers[idx], fields);
            saveDB(db);
            return true;
        },
        logout: function () {
            localStorage.removeItem(SESSION_KEY);
        },
        chat: function (message, context) {
            context = context || {};
            var db = loadDB();
            var lower = String(message || '').trim().toLowerCase();
            var words = lower.split(/[^a-z0-9]+/).filter(Boolean);

            var matchedCat = matchFuzzy(db.categories, 'category_name', lower, words, true);
            var matchedLoc = matchFuzzy(db.locations, 'location_name', lower, words, false);
            var wantsAll = ['all worker', 'show worker', 'available worker', 'best worker', 'top worker', 'find worker']
                .some(function (p) { return lower.indexOf(p) !== -1; }) || lower === 'workers';

            var effCat = matchedCat;
            var effLoc = matchedLoc;
            if (!effCat && effLoc && context.category_id) {
                effCat = db.categories.find(function (c) { return Number(c.category_id) === Number(context.category_id); }) || null;
            }

            if (effCat || effLoc || wantsAll) {
                var workers = this.getWorkers(effCat ? effCat.category_id : null, effLoc ? effLoc.location_id : null).slice(0, 6);
                var qp = [];
                if (effCat) qp.push('category_id=' + effCat.category_id);
                if (effLoc) qp.push('location_id=' + effLoc.location_id);
                var desc = ((effCat ? effCat.category_name + 's' : 'workers') + (effLoc ? ' in ' + effLoc.location_name : '')).trim();
                return {
                    reply: workers.length ? ('Here are the top ' + desc + ' (sorted by experience):') : ('No ' + desc + ' found yet.'),
                    workers: workers.map(function (w) {
                        return { name: w.name, mobile: w.mobile, category: w.cname, location: w.lname, experience: Number(w.work_experience || 0) };
                    }),
                    link: 'worker_category.html' + (qp.length ? '?' + qp.join('&') : ''),
                    context: {
                        category_id: effCat ? effCat.category_id : null,
                        location_id: effLoc ? effLoc.location_id : null
                    }
                };
            }

            if (lower.indexOf('register') !== -1 || lower.indexOf('sign up') !== -1 || lower.indexOf('join') !== -1) {
                return { reply: 'Workers can register in seconds using their name, mobile number, and password.', workers: [], link: 'reg.html', context: context };
            }
            if (lower.indexOf('login') !== -1 || lower.indexOf('sign in') !== -1 || lower.indexOf('profile') !== -1) {
                return { reply: 'Sign in with demo mobile 9876543210 / password "password" or register a new account.', workers: [], link: 'login.html', context: context };
            }
            if (lower.indexOf('categor') !== -1 || lower.indexOf('service') !== -1 || lower.indexOf('skill') !== -1) {
                return { reply: 'Available categories: ' + db.categories.map(function (c) { return c.category_name; }).join(', ') + '.', workers: [], link: 'index.html', context: context };
            }
            if (lower.indexOf('location') !== -1 || lower.indexOf('city') !== -1 || lower.indexOf('cities') !== -1) {
                return { reply: 'Available cities: ' + db.locations.map(function (l) { return l.location_name; }).join(', ') + '.', workers: [], link: 'index.html', context: context };
            }
            return {
                reply: 'Try asking: "electrician in Kolhapur", "my tap is leaking in Pune", or "show all workers".',
                workers: [],
                link: null,
                context: context
            };
        },
        renderChrome: function (workerNav) {
            var banner = '<div style="background:#302c51;color:#fff;text-align:center;padding:7px 12px;font-size:13px;">' +
                '<strong>Live Interactive Demo</strong> (GitHub Pages) &mdash; Demo Login: <code>9876543210</code> / <code>password</code>' +
                '</div>';
            var navLinks = workerNav
                ? '<li class="nav-item"><a href="dashboard.html" class="nav-link">Dashboard</a></li>' +
                  '<li class="nav-item"><a href="worker_profile.html" class="nav-link">Worker Profile</a></li>' +
                  '<li class="nav-item"><a href="index.html" class="nav-link">Public Home</a></li>' +
                  '<li class="nav-item"><a href="#" id="wrsDemoLogout" class="nav-link">Logout</a></li>'
                : '<li class="nav-item"><a href="index.html" class="nav-link">Home</a></li>' +
                  '<li class="nav-item"><a href="aboutus.html" class="nav-link">About Us</a></li>' +
                  '<li class="nav-item"><a href="contact.html" class="nav-link">Contact</a></li>' +
                  '<li class="nav-item"><a href="login.html" class="nav-link">Login</a></li>' +
                  '<li class="nav-item"><a href="reg.html" class="nav-link">Register</a></li>';

            var headerEl = document.getElementById('wrsHeader');
            if (headerEl) {
                headerEl.innerHTML = banner +
                    '<div class="navbar-area sticky-top">' +
                    '<div class="main-nav"><div class="container"><nav class="navbar navbar-expand-md navbar-light">' +
                    '<a class="navbar-brand" href="index.html"><span class="wrs-brand">Worker Recommendation System</span></a>' +
                    '<div class="collapse navbar-collapse mean-menu"><ul class="navbar-nav ms-auto">' + navLinks + '</ul></div>' +
                    '</nav></div></div></div>';
            }

            var footerEl = document.getElementById('wrsFooter');
            if (footerEl) {
                footerEl.innerHTML =
                    '<footer class="footer-area pt-100"><div class="container"><div class="row">' +
                    '<div class="col-sm-6 col-lg-4"><div class="footer-item"><div class="footer-logo">' +
                    '<h3 style="color:white;margin-bottom:12px;">Worker Recommendation System</h3>' +
                    '<p style="color:rgba(255,255,255,0.8);font-size:14px;">Connecting citizens with verified local skilled workers across categories and locations.</p>' +
                    '</div></div></div>' +
                    '<div class="col-sm-6 col-lg-4"><div class="footer-item"><div class="footer-links"><h3>Quick Links</h3><ul>' +
                    '<li><a href="index.html"><i class="icofont-simple-right"></i>Home</a></li>' +
                    '<li><a href="aboutus.html"><i class="icofont-simple-right"></i>About Us</a></li>' +
                    '<li><a href="contact.html"><i class="icofont-simple-right"></i>Contact</a></li>' +
                    '<li><a href="login.html"><i class="icofont-simple-right"></i>Worker Login</a></li>' +
                    '<li><a href="reg.html"><i class="icofont-simple-right"></i>Worker Registration</a></li>' +
                    '</ul></div></div></div>' +
                    '<div class="col-sm-6 col-lg-4"><div class="footer-item"><div class="footer-contact"><h3>Contact Info</h3><div class="contact-inner"><ul>' +
                    '<li><i class="icofont-location-pin"></i><a href="contact.html">Kolhapur, Maharashtra</a></li>' +
                    '<li><i class="icofont-ui-call"></i><a href="tel:+911234567890">+91 123-456-7890</a></li>' +
                    '</ul></div></div></div></div>' +
                    '</div><div class="copyright-area"><p>Copyright &copy; ' + new Date().getFullYear() + ' Worker Recommendation System</p></div></div></footer>' +
                    '<button type="button" id="wrsChatToggle" class="wrs-chat-toggle"><i class="icofont-ui-chat"></i> Worker Assistant</button>' +
                    '<div id="wrsChatWindow" class="wrs-chat-window">' +
                    '<div class="wrs-chat-header"><h4>Worker Assistant</h4><div style="display:flex;align-items:center;gap:10px;">' +
                    '<button type="button" id="wrsChatClear" class="wrs-chat-clear">Clear</button>' +
                    '<button type="button" id="wrsChatClose" class="wrs-chat-close">&times;</button></div></div>' +
                    '<div id="wrsChatMessages" class="wrs-chat-messages"><div class="wrs-chat-msg bot">Hi! Ask me to find a worker by skill, problem, or city (e.g. "my tap is leaking in Pune" or "electrician in Kolhapur").</div></div>' +
                    '<div class="wrs-chat-chips">' +
                    '<button type="button" class="wrs-chat-chip" data-q="electrician in Kolhapur">Electrician in Kolhapur</button>' +
                    '<button type="button" class="wrs-chat-chip" data-q="plumber in Pune">Plumber in Pune</button>' +
                    '<button type="button" class="wrs-chat-chip" data-q="show all workers">All Workers</button>' +
                    '<button type="button" class="wrs-chat-chip" data-q="show categories">Categories</button>' +
                    '</div>' +
                    '<form id="wrsChatForm" class="wrs-chat-input-row"><input type="text" id="wrsChatInput" placeholder="Ask about workers..." autocomplete="off"><button type="submit">Send</button></form>' +
                    '</div>';
            }

            var logoutBtn = document.getElementById('wrsDemoLogout');
            if (logoutBtn) {
                logoutBtn.addEventListener('click', function (e) {
                    e.preventDefault();
                    WRS_DEMO.logout();
                    window.location.href = 'login.html';
                });
            }

            initDemoChat();
        }
    };

    function initDemoChat() {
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

        function appendMsg(text, sender, workers, link) {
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
        }

        function send(text) {
            var t = (text || '').trim();
            if (!t) return;
            appendMsg(t, 'user');
            inputEl.value = '';
            var res = WRS_DEMO.chat(t, chatContext);
            chatContext = res.context || {};
            appendMsg(res.reply, 'bot', res.workers, res.link);
        }

        toggleBtn.addEventListener('click', function () {
            chatWin.classList.toggle('open');
            if (chatWin.classList.contains('open')) inputEl.focus();
        });
        closeBtn.addEventListener('click', function () { chatWin.classList.remove('open'); });
        if (clearBtn) {
            clearBtn.addEventListener('click', function () {
                chatContext = {};
                messagesEl.innerHTML = '';
                appendMsg('Hi! Ask me to find a worker by skill, problem, or city.', 'bot');
            });
        }
        formEl.addEventListener('submit', function (e) { e.preventDefault(); send(inputEl.value); });
        chips.forEach(function (c) { c.addEventListener('click', function () { send(c.getAttribute('data-q')); }); });
    }
})();

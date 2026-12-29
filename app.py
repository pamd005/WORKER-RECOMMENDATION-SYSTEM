"""Lightweight Python + SQLite runner for the Worker Recommendation System.

Serves the existing frontend assets and pages from ./wrs/ using Python's
standard library and a local SQLite database (./database/wrs_mayu.db),
requiring no XAMPP, PHP, MySQL, or external Python packages.
"""

from __future__ import annotations

import difflib
import hashlib
import hmac
import html
import http.cookies
import json
import mimetypes
import os
import re
import secrets
import sqlite3
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

BASE_DIR = Path(__file__).resolve().parent
WRS_DIR = BASE_DIR / "wrs"
DB_PATH = BASE_DIR / "database" / "wrs_mayu.db"
PORT = int(os.environ.get("PORT", "8000"))

SESSIONS: dict[str, int] = {}
CSRF_TOKENS: set[str] = set()
LOGIN_ATTEMPTS: dict[str, list[float]] = {}
MOBILE_RE = re.compile(r"^[0-9]{10,15}$")


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000)
    return f"pbkdf2_sha256${salt}${dk.hex()}"


def verify_password(password: str, stored: str) -> bool:
    if stored.startswith("pbkdf2_sha256$"):
        _, salt, expected_hex = stored.split("$", 2)
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000)
        return hmac.compare_digest(dk.hex(), expected_hex)
    return hmac.compare_digest(password, stored)


def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with get_db() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS tbl_category (
                category_id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_name TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS tbl_locations (
                location_id INTEGER PRIMARY KEY AUTOINCREMENT,
                location_name TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS tbl_workers (
                worker_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                mobile TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                age INTEGER,
                gender TEXT,
                address TEXT,
                work_category_id INTEGER,
                location_id INTEGER,
                work_experience INTEGER,
                FOREIGN KEY (work_category_id) REFERENCES tbl_category(category_id),
                FOREIGN KEY (location_id) REFERENCES tbl_locations(location_id)
            );
            """
        )

        if conn.execute("SELECT COUNT(*) FROM tbl_category").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO tbl_category (category_id, category_name) VALUES (?, ?)",
                [
                    (1, "Electrician"),
                    (2, "Plumber"),
                    (3, "Carpenter"),
                    (4, "Housekeeper"),
                    (5, "Painter"),
                    (6, "Mechanic"),
                ],
            )

        if conn.execute("SELECT COUNT(*) FROM tbl_locations").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO tbl_locations (location_id, location_name) VALUES (?, ?)",
                [
                    (1, "Kolhapur"),
                    (2, "Pune"),
                    (3, "Mumbai"),
                    (4, "Sangli"),
                    (5, "Satara"),
                ],
            )

        if conn.execute("SELECT COUNT(*) FROM tbl_workers").fetchone()[0] == 0:
            demo_hash = hash_password("password")
            conn.executemany(
                """
                INSERT INTO tbl_workers
                (worker_id, name, mobile, password, age, gender, address, work_category_id, location_id, work_experience)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (1, "Rajesh Patil", "9876543210", demo_hash, 32, "Male", "Rajarampuri 4th Lane, Kolhapur", 1, 1, 7),
                    (2, "Suresh Kulkarni", "9876543211", demo_hash, 29, "Male", "Kothrud, Pune", 2, 2, 5),
                    (3, "Anita Deshmukh", "9876543212", demo_hash, 35, "Female", "Dadar West, Mumbai", 4, 3, 8),
                    (4, "Vikram Jadhav", "9876543213", demo_hash, 27, "Male", "Shahupuri, Kolhapur", 3, 1, 4),
                ],
            )
        conn.commit()


def read_wrs_fragment(filename: str) -> str:
    return (WRS_DIR / filename).read_text(encoding="utf-8", errors="replace")


def render_with_layout(body: str, worker_nav: bool = False) -> str:
    header = read_wrs_fragment("header_worker.php" if worker_nav else "header.php")
    footer = read_wrs_fragment("footer.php").replace("<?php echo date('Y'); ?>", str(datetime.now().year))
    return f"{header}\n{body}\n{footer}"


def esc(value: object) -> str:
    return html.escape("" if value is None else str(value), quote=True)


class WRSHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        print(f"[{self.address_string()}] {format % args}")

    def _send_security_headers(self) -> None:
        self.send_header("X-Frame-Options", "SAMEORIGIN")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header("Permissions-Policy", "geolocation=(), microphone=(), camera=()")

    def _get_cookie(self, name: str) -> str | None:
        cookie_header = self.headers.get("Cookie")
        if not cookie_header:
            return None
        cookie = http.cookies.SimpleCookie()
        cookie.load(cookie_header)
        morsel = cookie.get(name)
        return morsel.value if morsel else None

    def _ensure_csrf_token(self) -> tuple[str, str | None]:
        existing = self._get_cookie("wrs_csrf")
        if existing and existing in CSRF_TOKENS:
            return existing, None
        token = secrets.token_hex(24)
        CSRF_TOKENS.add(token)
        return token, f"wrs_csrf={token}; Path=/; HttpOnly; SameSite=Lax"

    def _verify_csrf(self, form: dict[str, str]) -> bool:
        cookie_tok = self._get_cookie("wrs_csrf")
        form_tok = form.get("csrf_token", "")
        return bool(cookie_tok and form_tok and cookie_tok in CSRF_TOKENS and hmac.compare_digest(cookie_tok, form_tok))

    def _check_rate_limit(self, max_attempts: int = 5, window_sec: int = 300) -> bool:
        ip = self.client_address[0]
        now = time.time()
        recent = [t for t in LOGIN_ATTEMPTS.get(ip, []) if (now - t) < window_sec]
        LOGIN_ATTEMPTS[ip] = recent
        return len(recent) < max_attempts

    def _record_failed_login(self) -> None:
        ip = self.client_address[0]
        LOGIN_ATTEMPTS.setdefault(ip, []).append(time.time())

    def _clear_login_attempts(self) -> None:
        LOGIN_ATTEMPTS.pop(self.client_address[0], None)

    def _current_worker_id(self) -> int | None:
        token = self._get_cookie("wrs_session")
        return SESSIONS.get(token) if token else None

    def _send_html(self, content: str, status: int = 200, set_cookie: str | None = None) -> None:
        data = content.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self._send_security_headers()
        if set_cookie:
            self.send_header("Set-Cookie", set_cookie)
        self.end_headers()
        self.wfile.write(data)

    def _redirect(self, location: str, set_cookie: str | None = None) -> None:
        self.send_response(302)
        self.send_header("Location", location)
        self._send_security_headers()
        if set_cookie:
            self.send_header("Set-Cookie", set_cookie)
        self.end_headers()

    def _send_json(self, payload: dict[str, object], status: int = 200) -> None:
        data = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self._send_security_headers()
        self.end_headers()
        self.wfile.write(data)

    def _read_raw_body(self) -> bytes:
        length = int(self.headers.get("Content-Length", "0"))
        return self.rfile.read(length)

    def _read_form(self) -> dict[str, str]:
        raw = self._read_raw_body().decode("utf-8", errors="replace")
        parsed = parse_qs(raw, keep_blank_values=True)
        return {k: v[0] for k, v in parsed.items()}

    def _serve_static(self, rel_path: str) -> bool:
        target = (WRS_DIR / rel_path.lstrip("/")).resolve()
        if not str(target).startswith(str(WRS_DIR.resolve())) or not target.is_file():
            return False
        if target.suffix.lower() == ".php":
            return False
        mime, _ = mimetypes.guess_type(str(target))
        data = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", mime or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
        return True

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        qs = {k: v[0] for k, v in parse_qs(parsed.query, keep_blank_values=True).items()}

        if path in ("/", "/index.php"):
            self._handle_index()
        elif path == "/worker_category.php":
            self._handle_worker_category(qs)
        elif path == "/login.php":
            self._handle_login(qs)
        elif path == "/reg.php":
            self._handle_reg(qs)
        elif path == "/dashboard.php":
            self._handle_dashboard(qs)
        elif path == "/worker_profile.php":
            self._handle_worker_profile(qs)
        elif path == "/logout.php":
            self._handle_logout()
        elif path == "/aboutus.php":
            self._handle_static_php("aboutus.php")
        elif path == "/contact.php":
            self._handle_static_php("contact.php")
        elif path == "/events.php":
            self._handle_static_php("events.php")
        elif self._serve_static(path):
            return
        else:
            self._send_html("<h1>404 Not Found</h1>", status=404)

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        if path == "/chatbot.php":
            self._handle_chatbot()
            return

        form = self._read_form()

        if path == "/check_login.php":
            self._handle_check_login(form)
        elif path == "/insert_worker.php":
            self._handle_insert_worker(form)
        elif path == "/update_profile.php":
            self._handle_update_profile(form)
        else:
            self._send_html("<h1>404 Not Found</h1>", status=404)

    def _handle_static_php(self, filename: str) -> None:
        raw = read_wrs_fragment(filename)
        cleaned = (
            raw.replace('<?php include("header.php"); ?>', "")
            .replace('<?php include("header.php");?>', "")
            .replace('<?php include("footer.php"); ?>', "")
            .replace('<?php include("footer.php");?>', "")
            .replace('<?php include("footer.php");', "")
        )
        self._send_html(render_with_layout(cleaned, worker_nav=False))

    def _handle_index(self) -> None:
        with get_db() as conn:
            categories = conn.execute("SELECT * FROM tbl_category").fetchall()
            locations = conn.execute("SELECT * FROM tbl_locations").fetchall()

        cat_opts = "".join(
            f'<option value="{c["category_id"]}">{esc(c["category_name"])}</option>'
            for c in categories
        )
        loc_opts = "".join(
            f'<option value="{l["location_id"]}">{esc(l["location_name"])}</option>'
            for l in locations
        )
        cards = "".join(
            f"""
            <div class="col-sm-6 col-lg-4">
                <a href="worker_category.php?category_id={c["category_id"]}">
                    <div class="wrs-category-card">
                        <div class="wrs-category-icon">
                            <i class="icofont-worker"></i>
                        </div>
                        <h3>{esc(c["category_name"])}</h3>
                        <span>View Workers &rarr;</span>
                    </div>
                </a>
            </div>
            """
            for c in categories
        )

        body = f"""
        <div class="page-title-area title-bg-eight wrs-hero">
            <div class="container">
                <div class="banner-content">
                    <h1>Find Trusted Local Workers in Minutes</h1>
                    <p>Browse skilled electricians, plumbers, carpenters, housekeepers, and more near your location.</p>
                    <div class="wrs-hero-actions">
                        <a class="common-btn banner-btn" href="login.php">Worker Login</a>
                        <a class="common-btn banner-btn" href="reg.php">Register as Worker</a>
                    </div>
                </div>
            </div>
        </div>
        <section class="wrs-search-section">
            <div class="container">
                <div class="section-title">
                    <h2>Search Worker</h2>
                    <p>Filter by skill category and city to find the right worker for your task.</p>
                </div>
                <div class="row justify-content-center">
                    <div class="col-lg-10">
                        <div class="wrs-search-box">
                            <form action="worker_category.php" method="GET">
                                <div class="row g-3 align-items-center">
                                    <div class="col-md-5">
                                        <select class="form-control" name="category_id">
                                            <option value="">All Worker Categories</option>
                                            {cat_opts}
                                        </select>
                                    </div>
                                    <div class="col-md-5">
                                        <select class="form-control" name="location_id">
                                            <option value="">All Locations</option>
                                            {loc_opts}
                                        </select>
                                    </div>
                                    <div class="col-md-2">
                                        <button type="submit" class="btn wrs-search-btn">Search</button>
                                    </div>
                                </div>
                            </form>
                        </div>
                    </div>
                </div>
            </div>
        </section>
        <section class="team-area four pt-100 pb-70">
            <div class="container">
                <div class="section-title">
                    <h2>Worker Categories</h2>
                    <p>Select a category to view available workers.</p>
                </div>
                <div class="row">{cards}</div>
            </div>
        </section>
        """
        self._send_html(render_with_layout(body, worker_nav=False))

    def _handle_worker_category(self, qs: dict[str, str]) -> None:
        cat_id = int(qs["category_id"]) if qs.get("category_id", "").isdigit() else 0
        loc_id = int(qs["location_id"]) if qs.get("location_id", "").isdigit() else 0

        sql = """
            SELECT w.*, l.location_name AS lname
            FROM tbl_workers w
            LEFT JOIN tbl_locations l ON l.location_id = w.location_id
            WHERE 1=1
        """
        params: list[int] = []
        if cat_id > 0:
            sql += " AND w.work_category_id = ?"
            params.append(cat_id)
        if loc_id > 0:
            sql += " AND w.location_id = ?"
            params.append(loc_id)

        with get_db() as conn:
            workers = conn.execute(sql, params).fetchall()
            title = "All Workers"
            if cat_id > 0:
                cat = conn.execute(
                    "SELECT category_name FROM tbl_category WHERE category_id = ?", (cat_id,)
                ).fetchone()
                if cat:
                    title = cat["category_name"]

        if workers:
            cards = "".join(
                f"""
                <div class="col-md-6 col-lg-4">
                    <div class="wrs-worker-card">
                        <h3>{esc(w["name"])}</h3>
                        <ul class="wrs-worker-meta">
                            <li><strong>Mobile:</strong> <span>{esc(w["mobile"])}</span></li>
                            <li><strong>Gender:</strong> <span>{esc(w["gender"] or "N/A")}</span></li>
                            <li><strong>Location:</strong> <span>{esc(w["lname"] or "N/A")}</span></li>
                            <li><strong>Address:</strong> <span>{esc(w["address"] or "N/A")}</span></li>
                            <li><strong>Experience:</strong> <span>{esc(w["work_experience"] or 0)} yrs</span></li>
                        </ul>
                    </div>
                </div>
                """
                for w in workers
            )
        else:
            cards = """
            <div class="col-12 text-center py-4">
                <h3>No Worker Found</h3>
                <p class="text-muted mb-3">Try selecting a different category or location.</p>
                <a href="index.php" class="common-btn">Back to Search</a>
            </div>
            """

        body = f"""
        <div class="page-title-area title-bg-one">
            <div class="d-table"><div class="d-table-cell"><div class="container">
                <div class="title-item">
                    <h2>{esc(title)}</h2>
                    <ul><li><a href="index.php">Home</a></li><li><span>Workers</span></li></ul>
                </div>
            </div></div></div>
        </div>
        <section class="team-area four pt-100 pb-70">
            <div class="container"><div class="row">{cards}</div></div>
        </section>
        """
        self._send_html(render_with_layout(body, worker_nav=False))

    def _handle_login(self, qs: dict[str, str]) -> None:
        csrf_tok, csrf_cookie = self._ensure_csrf_token()
        msg = ""
        if qs.get("status") == "failed":
            msg = '<div class="alert alert-danger" role="alert">Wrong mobile number or password. Please try again.</div>'
        elif qs.get("status") == "rate_limited":
            msg = '<div class="alert alert-warning" role="alert">Too many failed login attempts. Please wait a few minutes and try again.</div>'
        elif qs.get("status") == "csrf":
            msg = '<div class="alert alert-danger" role="alert">Invalid or expired form token. Please try again.</div>'
        elif "registered" in qs:
            msg = '<div class="alert alert-success" role="alert">Registration successful! Please sign in.</div>'

        body = f"""
        <section class="wrs-auth-section">
            <div class="container">
                <div class="row justify-content-center">
                    <div class="col-md-7 col-lg-5">
                        <div class="wrs-panel">
                            <h2 class="text-center">Worker Login</h2>
                            <p class="text-center text-muted mb-4">Sign in with your registered mobile number.</p>
                            {msg}
                            <form action="check_login.php" method="post">
                                <input type="hidden" name="csrf_token" value="{esc(csrf_tok)}">
                                <div class="form-group">
                                    <label for="mobile">Mobile Number</label>
                                    <input type="text" class="form-control" id="mobile" name="mobile" placeholder="Enter mobile number" required>
                                </div>
                                <div class="form-group">
                                    <label for="password">Password</label>
                                    <input type="password" class="form-control" id="password" name="password" placeholder="Enter password" required>
                                </div>
                                <button type="submit" class="btn wrs-btn-primary w-100 mt-2">Login</button>
                            </form>
                            <div class="text-center mt-4">
                                <span class="text-muted">New user?</span>
                                <a href="reg.php" style="color: #ff6015; font-weight: 600;">Register Now</a>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </section>
        """
        self._send_html(render_with_layout(body, worker_nav=False), set_cookie=csrf_cookie)

    def _handle_reg(self, qs: dict[str, str]) -> None:
        csrf_tok, csrf_cookie = self._ensure_csrf_token()
        msg = ""
        if qs.get("status") == "failed":
            msg = '<div class="alert alert-danger" role="alert">User already exists. Please try another mobile number.</div>'
        elif qs.get("status") == "invalid":
            msg = '<div class="alert alert-warning" role="alert">Please enter a valid 10-15 digit mobile number and a password of at least 6 characters.</div>'

        body = f"""
        <section class="wrs-auth-section">
            <div class="container">
                <div class="row justify-content-center">
                    <div class="col-md-7 col-lg-5">
                        <div class="wrs-panel">
                            <h2 class="text-center">Worker Registration</h2>
                            <p class="text-center text-muted mb-4">Create an account to list your skills and location.</p>
                            {msg}
                            <form action="insert_worker.php" method="post" onsubmit="return confirm_pass();">
                                <input type="hidden" name="csrf_token" value="{esc(csrf_tok)}">
                                <div class="form-group">
                                    <label for="name">Full Name</label>
                                    <input type="text" class="form-control" id="name" name="name" placeholder="Enter your full name" required>
                                </div>
                                <div class="form-group">
                                    <label for="mobile">Mobile Number</label>
                                    <input type="text" class="form-control" id="mobile" name="mobile" placeholder="Enter mobile number" required>
                                </div>
                                <div class="form-group">
                                    <label for="password">Password</label>
                                    <input type="password" class="form-control" id="password" name="password" placeholder="Create password (min 6 chars)" required>
                                </div>
                                <div class="form-group">
                                    <label for="confirm_password">Confirm Password</label>
                                    <input type="password" class="form-control" id="confirm_password" placeholder="Re-enter password" required>
                                </div>
                                <button type="submit" class="btn wrs-btn-primary w-100 mt-2">Register</button>
                            </form>
                            <div class="text-center mt-4">
                                <span class="text-muted">Already have an account?</span>
                                <a href="login.php" style="color: #ff6015; font-weight: 600;">Login Now</a>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </section>
        <script>
            function confirm_pass() {{
                if (document.getElementById('password').value !== document.getElementById('confirm_password').value) {{
                    alert("Password does not match");
                    return false;
                }}
                return true;
            }}
        </script>
        """
        self._send_html(render_with_layout(body, worker_nav=False), set_cookie=csrf_cookie)

    def _handle_check_login(self, form: dict[str, str]) -> None:
        if not self._verify_csrf(form):
            self._redirect("login.php?status=csrf")
            return
        if not self._check_rate_limit():
            self._redirect("login.php?status=rate_limited")
            return

        mobile = form.get("mobile", "").strip()
        password = form.get("password", "")
        with get_db() as conn:
            row = conn.execute(
                "SELECT worker_id, password FROM tbl_workers WHERE mobile = ?", (mobile,)
            ).fetchone()
        if row and verify_password(password, row["password"]):
            self._clear_login_attempts()
            token = secrets.token_urlsafe(24)
            SESSIONS[token] = int(row["worker_id"])
            self._redirect("dashboard.php?status=success", set_cookie=f"wrs_session={token}; Path=/; HttpOnly; SameSite=Lax")
        else:
            self._record_failed_login()
            self._redirect("login.php?status=failed")

    def _handle_insert_worker(self, form: dict[str, str]) -> None:
        if not self._verify_csrf(form):
            self._redirect("reg.php?status=invalid")
            return
        name = form.get("name", "").strip()
        mobile = form.get("mobile", "").strip()
        password = form.get("password", "")
        if not name or not MOBILE_RE.match(mobile) or len(password) < 6:
            self._redirect("reg.php?status=invalid")
            return

        with get_db() as conn:
            exists = conn.execute(
                "SELECT worker_id FROM tbl_workers WHERE mobile = ?", (mobile,)
            ).fetchone()
            if exists:
                self._redirect("reg.php?status=failed")
                return
            conn.execute(
                "INSERT INTO tbl_workers (name, mobile, password) VALUES (?, ?, ?)",
                (name, mobile, hash_password(password)),
            )
            conn.commit()
        self._redirect("login.php?registered=1")

    def _handle_dashboard(self, qs: dict[str, str]) -> None:
        if not self._current_worker_id():
            self._redirect("login.php")
            return
        banner = (
            '<h2 style="color:yellow;text-align:center">Login Successful...!!</h2>'
            if qs.get("status") == "success"
            else ""
        )
        body = f"""
        <div class="banner-area-two three">
            <div class="page-title-area title-bg-eight">
                <div class="d-table"><div class="d-table-cell"><div class="container">
                    <div class="banner-content text-center">
                        <h3>Dashboard</h3>
                        {banner}
                        <h1>Welcome to WRS..!!</h1>
                    </div>
                </div></div></div>
            </div>
        </div>
        """
        self._send_html(render_with_layout(body, worker_nav=True))

    def _handle_worker_profile(self, qs: dict[str, str]) -> None:
        worker_id = self._current_worker_id()
        if not worker_id:
            self._redirect("login.php")
            return

        csrf_tok, csrf_cookie = self._ensure_csrf_token()

        with get_db() as conn:
            w = conn.execute("SELECT * FROM tbl_workers WHERE worker_id = ?", (worker_id,)).fetchone()
            categories = conn.execute("SELECT * FROM tbl_category").fetchall()
            locations = conn.execute("SELECT * FROM tbl_locations").fetchall()

        if not w:
            self._redirect("logout.php")
            return

        cat_opts = "".join(
            f'<option value="{c["category_id"]}" {"selected" if c["category_id"] == w["work_category_id"] else ""}>{esc(c["category_name"])}</option>'
            for c in categories
        )
        loc_opts = "".join(
            f'<option value="{l["location_id"]}" {"selected" if l["location_id"] == w["location_id"] else ""}>{esc(l["location_name"])}</option>'
            for l in locations
        )
        msg = '<div class="alert alert-success" role="alert">Profile updated successfully.</div>' if qs.get("status") == "update" else ""

        body = f"""
        <section class="wrs-profile-section">
            <div class="container">
                <div class="row justify-content-center">
                    <div class="col-md-8 col-lg-6">
                        <div class="wrs-panel">
                            <h2 class="text-center">Worker Profile</h2>
                            <p class="text-center text-muted mb-4">Keep your details up to date so citizens can reach you.</p>
                            {msg}
                            <form action="update_profile.php" method="post">
                                <input type="hidden" name="csrf_token" value="{esc(csrf_tok)}">
                                <div class="form-group"><label>Worker ID</label>
                                    <input type="text" class="form-control" name="worker_id" value="{worker_id}" readonly></div>
                                <div class="form-group"><label>Name</label>
                                    <input type="text" class="form-control" name="name" value="{esc(w["name"])}" required></div>
                                <div class="form-group"><label>Mobile</label>
                                    <input type="text" class="form-control" name="mobile" value="{esc(w["mobile"])}" required></div>
                                <div class="form-group"><label>Gender</label>
                                    <div class="d-flex gap-4 pt-1">
                                        <label class="fw-normal d-flex align-items-center gap-2">
                                            <input type="radio" name="gender" value="Male" {"checked" if w["gender"] == "Male" else ""}> Male
                                        </label>
                                        <label class="fw-normal d-flex align-items-center gap-2">
                                            <input type="radio" name="gender" value="Female" {"checked" if w["gender"] == "Female" else ""}> Female
                                        </label>
                                    </div>
                                </div>
                                <div class="row">
                                    <div class="col-sm-6"><div class="form-group"><label>Age</label>
                                        <input type="number" class="form-control" name="age" value="{esc(w["age"])}" required></div></div>
                                    <div class="col-sm-6"><div class="form-group"><label>Experience (Years)</label>
                                        <input type="number" class="form-control" name="work_experience" value="{esc(w["work_experience"])}" required></div></div>
                                </div>
                                <div class="form-group"><label>Address</label>
                                    <input type="text" class="form-control" name="address" value="{esc(w["address"])}" required></div>
                                <div class="row">
                                    <div class="col-sm-6"><div class="form-group"><label>Work Category</label>
                                        <select class="form-control" name="work_category_id" required>{cat_opts}</select></div></div>
                                    <div class="col-sm-6"><div class="form-group"><label>Work Location</label>
                                        <select class="form-control" name="location_id" required>{loc_opts}</select></div></div>
                                </div>
                                <button type="submit" class="btn wrs-btn-primary w-100 mt-2">Save Profile</button>
                            </form>
                        </div>
                    </div>
                </div>
            </div>
        </section>
        """
        self._send_html(render_with_layout(body, worker_nav=True), set_cookie=csrf_cookie)

    def _handle_update_profile(self, form: dict[str, str]) -> None:
        worker_id = self._current_worker_id()
        if not worker_id:
            self._redirect("login.php")
            return
        if not self._verify_csrf(form):
            self._redirect("worker_profile.php")
            return
        name = form.get("name", "").strip()
        mobile = form.get("mobile", "").strip()
        if not name or not MOBILE_RE.match(mobile):
            self._redirect("worker_profile.php")
            return

        with get_db() as conn:
            conn.execute(
                """
                UPDATE tbl_workers
                SET name = ?, mobile = ?, age = ?, address = ?, gender = ?,
                    work_category_id = ?, location_id = ?, work_experience = ?
                WHERE worker_id = ?
                """,
                (
                    form.get("name", "").strip(),
                    form.get("mobile", "").strip(),
                    int(form.get("age") or 0),
                    form.get("address", "").strip(),
                    form.get("gender", "").strip(),
                    int(form.get("work_category_id") or 0),
                    int(form.get("location_id") or 0),
                    int(form.get("work_experience") or 0),
                    worker_id,
                ),
            )
            conn.commit()
        self._redirect("worker_profile.php?status=update")

    def _handle_chatbot(self) -> None:
        raw = self._read_raw_body().decode("utf-8", errors="replace")
        message = ""
        context: dict[str, object] = {}
        try:
            payload = json.loads(raw) if raw.strip() else {}
            if isinstance(payload, dict):
                message = str(payload.get("message", "")).strip()
                if isinstance(payload.get("context"), dict):
                    context = payload["context"]
        except json.JSONDecodeError:
            parsed = parse_qs(raw, keep_blank_values=True)
            message = parsed.get("message", [""])[0].strip()

        if not message:
            self._send_json(
                {
                    "reply": 'Hi! Ask me to find a worker (e.g. "electrician in Kolhapur", "my tap is leaking", or "show all workers").',
                    "workers": [],
                    "link": None,
                    "context": context,
                }
            )
            return

        lower = message.lower()
        words = [w for w in re.split(r"[^a-z0-9]+", lower) if w]

        synonyms = {
            "electrician": ["electric", "electrition", "wiring", "wire", "light", "fan", "switch", "power", "fuse", "ac"],
            "plumber": ["plumb", "plumer", "pipe", "tap", "leak", "water", "sink", "bathroom", "toilet", "drain"],
            "carpenter": ["carpent", "wood", "furniture", "door", "window", "table", "chair", "cupboard", "cabinet"],
            "housekeeper": ["housekeep", "clean", "maid", "servant", "sweep", "mop", "wash", "domestic", "helper"],
            "painter": ["paint", "wall", "whitewash", "color", "colour", "brush"],
            "mechanic": ["mechan", "car", "bike", "vehicle", "engine", "garage", "puncture", "scooter", "repair"],
        }

        def match_fuzzy(items: list[sqlite3.Row], key: str, syn_map: dict[str, list[str]] | None = None) -> sqlite3.Row | None:
            for item in items:
                name_lower = item[key].lower()
                if name_lower in lower:
                    return item
                if syn_map:
                    for syn in syn_map.get(name_lower, []):
                        if syn in lower:
                            return item
            for item in items:
                name_lower = item[key].lower()
                for w in words:
                    if len(w) >= 4 and difflib.SequenceMatcher(None, w, name_lower).ratio() >= 0.78:
                        return item
            return None

        with get_db() as conn:
            categories = conn.execute("SELECT category_id, category_name FROM tbl_category").fetchall()
            locations = conn.execute("SELECT location_id, location_name FROM tbl_locations").fetchall()

            matched_cat = match_fuzzy(categories, "category_name", synonyms)
            matched_loc = match_fuzzy(locations, "location_name")

            wants_all_workers = any(
                p in lower
                for p in ("all worker", "show worker", "available worker", "best worker", "top worker", "find worker")
            ) or lower == "workers"

            effective_cat = matched_cat
            effective_loc = matched_loc
            if effective_cat is None and effective_loc is not None and context.get("category_id"):
                prev_id = int(context["category_id"])
                effective_cat = next((c for c in categories if int(c["category_id"]) == prev_id), None)

            if effective_cat is not None or effective_loc is not None or wants_all_workers:
                sql = """
                    SELECT w.name, w.mobile, w.work_experience, c.category_name, l.location_name
                    FROM tbl_workers w
                    LEFT JOIN tbl_category c ON c.category_id = w.work_category_id
                    LEFT JOIN tbl_locations l ON l.location_id = w.location_id
                    WHERE 1=1
                """
                params: list[int] = []
                query_parts: list[str] = []
                if effective_cat is not None:
                    sql += " AND w.work_category_id = ?"
                    params.append(int(effective_cat["category_id"]))
                    query_parts.append(f"category_id={effective_cat['category_id']}")
                if effective_loc is not None:
                    sql += " AND w.location_id = ?"
                    params.append(int(effective_loc["location_id"]))
                    query_parts.append(f"location_id={effective_loc['location_id']}")
                sql += " ORDER BY COALESCE(w.work_experience, 0) DESC LIMIT 6"

                rows = conn.execute(sql, params).fetchall()
                workers = [
                    {
                        "name": r["name"],
                        "mobile": r["mobile"],
                        "category": r["category_name"] or "Worker",
                        "location": r["location_name"] or "N/A",
                        "experience": int(r["work_experience"] or 0),
                    }
                    for r in rows
                ]
                desc = " ".join(
                    part
                    for part in [
                        f"{effective_cat['category_name']}s" if effective_cat else "workers",
                        f"in {effective_loc['location_name']}" if effective_loc else "",
                    ]
                    if part
                )
                reply = (
                    f"Here are the top {desc} (sorted by experience):"
                    if workers
                    else f"No {desc} found yet. Try another city or browse all categories."
                )
                self._send_json(
                    {
                        "reply": reply,
                        "workers": workers,
                        "link": "worker_category.php" + ("?" + "&".join(query_parts) if query_parts else ""),
                        "context": {
                            "category_id": int(effective_cat["category_id"]) if effective_cat else None,
                            "location_id": int(effective_loc["location_id"]) if effective_loc else None,
                        },
                    }
                )
                return

        if any(k in lower for k in ("register", "sign up", "join", "create account")):
            self._send_json(
                {
                    "reply": "Workers can register in seconds using their name, mobile number, and password.",
                    "workers": [],
                    "link": "reg.php",
                    "context": context,
                }
            )
            return

        if any(k in lower for k in ("login", "sign in", "profile")):
            self._send_json(
                {
                    "reply": "Sign in with your registered mobile number and password to update your skills, location, or experience.",
                    "workers": [],
                    "link": "login.php",
                    "context": context,
                }
            )
            return

        if any(k in lower for k in ("categor", "service", "skill")):
            names = ", ".join(c["category_name"] for c in categories)
            self._send_json(
                {
                    "reply": f"Available worker categories: {names}. Ask for any of them with a city!",
                    "workers": [],
                    "link": "index.php",
                    "context": context,
                }
            )
            return

        if any(k in lower for k in ("location", "city", "cities", "where")):
            names = ", ".join(l["location_name"] for l in locations)
            self._send_json(
                {
                    "reply": f"We currently have workers in: {names}.",
                    "workers": [],
                    "link": "index.php",
                    "context": context,
                }
            )
            return

        if any(k in lower for k in ("contact", "support", "phone")):
            self._send_json(
                {
                    "reply": "You can reach our support team on the Contact page.",
                    "workers": [],
                    "link": "contact.php",
                    "context": context,
                }
            )
            return

        cat_names = ", ".join(c["category_name"] for c in categories)
        loc_names = ", ".join(l["location_name"] for l in locations)
        self._send_json(
            {
                "reply": f'I can help you find workers! Try: "electrician in Kolhapur", "my pipe is leaking in Pune", or "show all workers". Categories: {cat_names} | Cities: {loc_names}.',
                "workers": [],
                "link": None,
                "context": context,
            }
        )

    def _handle_logout(self) -> None:
        cookie_header = self.headers.get("Cookie")
        was_logged_in = False
        if cookie_header:
            cookie = http.cookies.SimpleCookie()
            cookie.load(cookie_header)
            morsel = cookie.get("wrs_session")
            if morsel and morsel.value in SESSIONS:
                SESSIONS.pop(morsel.value, None)
                was_logged_in = True
        self._redirect(
            "login.php" if was_logged_in else "index.php",
            set_cookie="wrs_session=; Path=/; Max-Age=0",
        )


def main() -> None:
    init_db()
    server = ThreadingHTTPServer(("127.0.0.1", PORT), WRSHandler)
    print(f"Worker Recommendation System running at http://127.0.0.1:{PORT}/")
    server.serve_forever()


if __name__ == "__main__":
    main()

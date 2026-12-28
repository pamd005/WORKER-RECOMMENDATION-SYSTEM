"""Lightweight Python + SQLite runner for the Worker Recommendation System.

Serves the existing frontend assets and pages from ./wrs/ using Python's
standard library and a local SQLite database (./database/wrs_mayu.db),
requiring no XAMPP, PHP, MySQL, or external Python packages.
"""

from __future__ import annotations

import hashlib
import hmac
import html
import http.cookies
import mimetypes
import os
import secrets
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

BASE_DIR = Path(__file__).resolve().parent
WRS_DIR = BASE_DIR / "wrs"
DB_PATH = BASE_DIR / "database" / "wrs_mayu.db"
PORT = int(os.environ.get("PORT", "8000"))

SESSIONS: dict[str, int] = {}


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
    footer = read_wrs_fragment("footer.php")
    return f"{header}\n{body}\n{footer}"


def esc(value: object) -> str:
    return html.escape("" if value is None else str(value), quote=True)


class WRSHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        print(f"[{self.address_string()}] {format % args}")

    def _current_worker_id(self) -> int | None:
        cookie_header = self.headers.get("Cookie")
        if not cookie_header:
            return None
        cookie = http.cookies.SimpleCookie()
        cookie.load(cookie_header)
        morsel = cookie.get("wrs_session")
        if not morsel:
            return None
        return SESSIONS.get(morsel.value)

    def _send_html(self, content: str, status: int = 200) -> None:
        data = content.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _redirect(self, location: str, set_cookie: str | None = None) -> None:
        self.send_response(302)
        self.send_header("Location", location)
        if set_cookie:
            self.send_header("Set-Cookie", set_cookie)
        self.end_headers()

    def _read_form(self) -> dict[str, str]:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8", errors="replace")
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
            raw.replace('<?php include("header.php");?>', "")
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
            <div class="col-sm-3 col-lg-3">
                <a href="worker_category.php?category_id={c["category_id"]}">
                    <div class="team-item">
                        <div class="bottom">
                            <h3>{esc(c["category_name"])}</h3>
                            <span>View</span>
                        </div>
                    </div>
                </a>
            </div>
            """
            for c in categories
        )

        body = f"""
        <div class="banner-area-two three">
            <div class="page-title-area title-bg-eight">
                <div class="d-table"><div class="d-table-cell"><div class="container">
                    <div class="banner-content">
                        <h1>We help all of the people in need around the world</h1>
                        <a class="common-btn banner-btn" href="login.php">Login</a>
                        <a class="common-btn banner-btn" href="reg.php">Register</a>
                    </div>
                </div></div></div>
            </div>
        </div>
        <section class="team-area four pt-100 pb-70 bg-info">
            <div class="container">
                <div class="section-title">
                    <h2>Search Worker</h2>
                    <p>Find worker that you are looking for..</p>
                </div>
                <div class="row">
                    <form action="worker_category.php" method="GET">
                        <div class="row">
                            <div class="col-lg-3"></div>
                            <div class="col-lg-8">
                                <div class="row">
                                    <div class="col-lg-4">
                                        <select class="form-control" name="category_id">
                                            <option value="">Select Worker Category Here</option>
                                            {cat_opts}
                                        </select>
                                    </div>
                                    <div class="col-lg-4">
                                        <select class="form-control" name="location_id">
                                            <option value="">Select Location Here</option>
                                            {loc_opts}
                                        </select>
                                    </div>
                                    <div class="col-lg-4 text-left">
                                        <button type="submit" class="btn btn-danger">Search</button>
                                    </div>
                                </div>
                            </div>
                            <div class="col-lg-3"></div>
                        </div>
                    </form>
                </div>
            </div>
        </section>
        <section class="team-area four pt-100 pb-70">
            <div class="container">
                <div class="section-title">
                    <h2>Worker Category</h2>
                    <p>Select worker category that you are looking for..</p>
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
                <div class="col-sm-3 col-lg-3">
                    <div class="team-item">
                        <div class="bottom">
                            <h3>{esc(w["name"])}</h3>
                            <span>Mobile- {esc(w["mobile"])}</span>
                            <span>Gender- {esc(w["gender"] or "N/A")}</span>
                            <span>Address- {esc(w["address"] or "N/A")}</span>
                            <span>Location- {esc(w["lname"] or "N/A")}</span>
                            <span>Years of Experience - {esc(w["work_experience"] or 0)}</span>
                        </div>
                    </div>
                </div>
                """
                for w in workers
            )
        else:
            cards = "<h2>No Worker Found..</h2>"

        body = f"""
        <div class="page-title-area title-bg-one">
            <div class="d-table"><div class="d-table-cell"><div class="container">
                <div class="title-item">
                    <h2>{esc(title)}</h2>
                    <ul><li><a href="index.php">Home</a></li><li><span>Worker Category</span></li></ul>
                </div>
            </div></div></div>
        </div>
        <section class="team-area four pt-100 pb-70">
            <div class="container"><div class="row text-center">{cards}</div></div>
        </section>
        """
        self._send_html(render_with_layout(body, worker_nav=False))

    def _handle_login(self, qs: dict[str, str]) -> None:
        msg = ""
        if qs.get("status") == "failed":
            msg = '<h2 style="color:red">Wrong username or password..please try again</h2><br><br>'
        elif "registered" in qs:
            msg = '<h2 style="color:lightgreen">Registration successful! Please login.</h2><br><br>'

        self._send_html(
            f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Worker Recommendation System - Login</title>
    <style>
        body {{ background-image: url(2.jfif); background-repeat: no-repeat; background-size: 1700px 830px; }}
        h2 {{ color: white; display: inline; }}
    </style>
</head>
<body>
    <center>
        <h1 style="color: papayawhip; font-size:300%;">Worker Recommendation System</h1>
        <br><br><br>
        <h1 style="color:black;">LOGIN</h1>
        {msg}
        <form action="check_login.php" method="post">
            <h2><br>
                <input type="number" name="mobile" placeholder="Enter Mobile No." style="color: darkblue; font-size:80%; padding: 5px;" required><br><br>
                <input type="password" name="password" placeholder="Enter Password" style="color: darkblue; font-size:80%; padding: 5px;" required>
            </h2>
            <h4><input type="submit" value="Login" style="color: black; font-size:150%; padding: 5px; border-radius: 10px"><br><br></h4>
        </form>
        <br>
        <a href="reg.php" style="color:white">New User? Register Now</a>
    </center>
</body>
</html>"""
        )

    def _handle_reg(self, qs: dict[str, str]) -> None:
        msg = ""
        if qs.get("status") == "failed":
            msg = '<h2 style="color:red">User already exists..please try another mobile no.</h2><br><br>'
        elif qs.get("status") == "invalid":
            msg = '<h2 style="color:red">Please fill all required fields.</h2><br><br>'

        self._send_html(
            f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Worker Recommendation System - Register</title>
    <style>
        body {{ background-image: url(2.jfif); background-repeat: no-repeat; background-size: 1700px 830px; color: white; }}
        td {{ font-size: 20px; }}
    </style>
</head>
<body>
    <center>
        <h1 style="color: white; font-size:300%;">Registration Form</h1>
        <br><br><br><br><br><br>
        {msg}
        <form action="insert_worker.php" method="post">
            <table>
                <tr><td>Name</td><td><input type="text" name="name" id="name" style="color: darkred; font-size:80%; padding: 5px;" required></td></tr>
                <tr><td>Mobile</td><td><br><input type="number" name="mobile" id="mobile" style="color: darkblue; font-size:80%; padding: 5px;" required></td></tr>
                <tr><td>Password</td><td><br><input type="password" name="password" id="password" style="color: darkblue; font-size:80%; padding: 5px;" required></td></tr>
                <tr><td>Confirm Password</td><td><br><input type="password" id="confirm_password" style="color: darkblue; font-size:80%; padding: 5px;" required></td></tr>
                <tr><td></td><td><br><button type="submit" style="color: black; font-size:150%; padding: 5px; border-radius: 10px" onclick="return confirm_pass();">Register</button></td></tr>
            </table>
            <br>
            <a href="login.php" style="color:white">Already have account? Login Now</a>
        </form>
    </center>
    <script>
        function confirm_pass() {{
            if (document.getElementById('password').value !== document.getElementById('confirm_password').value) {{
                alert("Password does not match");
                return false;
            }}
            return true;
        }}
    </script>
</body>
</html>"""
        )

    def _handle_check_login(self, form: dict[str, str]) -> None:
        mobile = form.get("mobile", "").strip()
        password = form.get("password", "")
        with get_db() as conn:
            row = conn.execute(
                "SELECT worker_id, password FROM tbl_workers WHERE mobile = ?", (mobile,)
            ).fetchone()
        if row and verify_password(password, row["password"]):
            token = secrets.token_urlsafe(24)
            SESSIONS[token] = int(row["worker_id"])
            self._redirect("dashboard.php?status=success", set_cookie=f"wrs_session={token}; Path=/; HttpOnly")
        else:
            self._redirect("login.php?status=failed")

    def _handle_insert_worker(self, form: dict[str, str]) -> None:
        name = form.get("name", "").strip()
        mobile = form.get("mobile", "").strip()
        password = form.get("password", "")
        if not name or not mobile or not password:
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
        msg = '<h2 style="color:red;text-align:center">Profile Updated...</h2><br><br>' if qs.get("status") == "update" else ""

        body = f"""
        <br><br><br><br><br><br><br>
        <div class="row">
            {msg}
            <div class="col-lg-4"></div>
            <div class="col-lg-4">
                <h1 class="text-center">Worker Profile</h1><hr>
                <form action="update_profile.php" method="post">
                    <div class="form-group"><label>Worker Id:</label>
                        <input type="text" class="form-control" name="worker_id" value="{worker_id}" readonly></div><br>
                    <div class="form-group"><label>Name:</label>
                        <input type="text" class="form-control" name="name" value="{esc(w["name"])}" required></div><br>
                    <div class="form-group"><label>Mobile:</label>
                        <input type="number" class="form-control" name="mobile" value="{esc(w["mobile"])}" required></div><br>
                    <div class="form-group"><label>Gender:</label> &nbsp;
                        <input type="radio" name="gender" value="Male" {"checked" if w["gender"] == "Male" else ""}> Male &nbsp;&nbsp;
                        <input type="radio" name="gender" value="Female" {"checked" if w["gender"] == "Female" else ""}> Female</div><br>
                    <div class="form-group"><label>Age:</label>
                        <input type="number" class="form-control" name="age" value="{esc(w["age"])}" required></div><br>
                    <div class="form-group"><label>Address:</label>
                        <input type="text" class="form-control" name="address" value="{esc(w["address"])}" required></div><br>
                    <div class="form-group"><div class="row"><div class="col-lg-4"><label>Work Category:</label></div>
                        <div class="col-lg-4"><select class="form-control" name="work_category_id" required>{cat_opts}</select></div></div></div><br><br>
                    <div class="form-group"><div class="row"><div class="col-lg-4"><label>Work Location:</label></div>
                        <div class="col-lg-4"><select class="form-control" name="location_id" required>{loc_opts}</select></div></div></div><br>
                    <div class="form-group"><label>Work Experience: (In Years)</label>
                        <input type="number" class="form-control" name="work_experience" value="{esc(w["work_experience"])}" required></div><br>
                    <button type="submit" class="btn btn-primary">Update</button>
                </form>
            </div>
            <div class="col-lg-4"></div>
        </div><br><br>
        """
        self._send_html(render_with_layout(body, worker_nav=True))

    def _handle_update_profile(self, form: dict[str, str]) -> None:
        worker_id = self._current_worker_id()
        if not worker_id:
            self._redirect("login.php")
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

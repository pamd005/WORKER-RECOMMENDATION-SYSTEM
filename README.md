# Worker Recommendation System (WRS)

**Live Demo (GitHub Pages):** [https://pamd005.github.io/WORKER-RECOMMENDATION-SYSTEM/](https://pamd005.github.io/WORKER-RECOMMENDATION-SYSTEM/)

A full-stack web application that connects citizens with local skilled workers (electricians, plumbers, carpenters, housekeepers, painters, mechanics) filtered by skill category and location, while allowing workers to register, sign in, and manage their profiles.

---

## Table of Contents

1. [Features](#features)
2. [Tech Stack](#tech-stack)
3. [Project Structure](#project-structure)
4. [Database Schema](#database-schema)
5. [Routes & Endpoints](#routes--endpoints)
6. [How to Run](#how-to-run)
7. [Environment Variables](#environment-variables)
8. [Demo Credentials](#demo-credentials)
9. [Security & UI Improvements](#security--ui-improvements)
10. [Author](#author)

---

## Features

* **Search & Filter**: Filter workers by skill category and city/location from the home page (`wrs/index.php` -> `wrs/worker_category.php`).
* **Category Browsing**: Browse worker categories as responsive cards and view matching worker details (name, mobile, gender, location, address, years of experience).
* **Worker Portal**:
  * Worker registration with duplicate-mobile check and client-side password confirmation (`wrs/reg.php` -> `wrs/insert_worker.php`).
  * Session-based worker authentication (`wrs/login.php` -> `wrs/check_login.php`).
  * Protected worker dashboard (`wrs/dashboard.php`) and profile editor (`wrs/worker_profile.php` -> `wrs/update_profile.php`).
  * Clean session termination (`wrs/logout.php`).
* **Built-in Worker Assistant Chatbot**:
  * Floating chat widget across all pages (`wrs/footer.php`, `wrs/assets/js/wrs-chatbot.js`, `wrs/assets/css/wrs-custom.css`).
  * Backed by `wrs/chatbot.php` (PHP) and `/chatbot.php` (`app.py`) — queries live categories, locations, and workers from the database without requiring external API keys.
* **Dual Runtime Support**: Runs on **PHP 8.2 + MySQL 8.0** (Docker or XAMPP) or **Python 3.11 + SQLite** (zero external dependencies).

---

## Tech Stack

| Layer | Technology |
| --- | --- |
| **Frontend** | HTML5, CSS3, Bootstrap, jQuery, IcoFont, custom styles (`wrs/assets/css/wrs-custom.css`) |
| **Backend (Primary)** | PHP 8.2 (`mysqli` prepared statements, `password_hash` / `password_verify`) |
| **Database (Primary)** | MySQL 8.0 (`database/wrs_mayu.sql`) |
| **Local Runner (Zero-Setup)** | Python 3.11 standard library (`http.server` + `sqlite3` in `app.py`) |
| **Containerization** | Docker & Docker Compose (`Dockerfile`, `docker-compose.yml`) |
| **Windows Launcher** | Batch script (`run.bat`) |

---

## Project Structure

```text
WORKER-RECOMMENDATION-SYSTEM/
├── run.bat                         # One-click Windows launcher (Python, Docker, Git pull)
├── app.py                          # Zero-dependency Python + SQLite server
├── Dockerfile                      # PHP 8.2 + Apache image with mysqli & redis
├── docker-compose.yml              # Nginx LB + PHP replicas + MySQL 8.0 + Redis
├── nginx/
│   └── nginx.conf                  # Reverse proxy, load balancer & login rate limit
├── docs/                           # Static interactive demo for GitHub Pages
├── FINAL REPORT 1.pdf              # Original academic project report
├── README.md                       # Project documentation
├── database/
│   ├── wrs_mayu.sql                # MySQL schema and seed data
│   └── wrs_mayu.db                 # Auto-generated SQLite DB (created by app.py)
└── wrs/                            # PHP application & static frontend assets
    ├── connection.php              # Env-var aware MySQL connection
    ├── security.php                # Security headers, CSRF tokens & rate limiting
    ├── header.php                  # Public site header & navigation
    ├── header_worker.php           # Authenticated worker portal header
    ├── footer.php                  # Shared footer, scripts & chatbot widget
    ├── index.php                   # Home page, search form & category cards
    ├── worker_category.php         # Filtered worker listing page
    ├── login.php                   # Worker login form
    ├── check_login.php             # Login verification & session creation
    ├── reg.php                     # Worker registration form
    ├── insert_worker.php           # Registration handler
    ├── dashboard.php               # Protected worker dashboard
    ├── worker_profile.php          # Protected worker profile form
    ├── update_profile.php          # Profile update handler
    ├── logout.php                  # Session logout handler
    ├── chatbot.php                 # JSON API for the Worker Assistant chatbot
    ├── aboutus.php                 # About Us page
    ├── contact.php                 # Contact Info page
    ├── events.php                  # Events page
    ├── 2.jfif                      # Background image asset
    └── assets/
        ├── css/wrs-custom.css      # Custom UI, card, form & chatbot styles
        ├── js/wrs-chatbot.js       # Chatbot widget client logic
        ├── css/, js/, fonts/, img/ # Theme & vendor assets
```

---

## Database Schema

Database name: `wrs_mayu` (defined in `database/wrs_mayu.sql` for MySQL and initialized automatically in `database/wrs_mayu.db` by `app.py` for SQLite).

### `tbl_category`
| Column | Type | Notes |
| --- | --- | --- |
| `category_id` | `INT` (PK, Auto Increment) | Category identifier |
| `category_name` | `VARCHAR(100)` | e.g. Electrician, Plumber, Carpenter, Housekeeper, Painter, Mechanic |

### `tbl_locations`
| Column | Type | Notes |
| --- | --- | --- |
| `location_id` | `INT` (PK, Auto Increment) | Location identifier |
| `location_name` | `VARCHAR(100)` | e.g. Kolhapur, Pune, Mumbai, Sangli, Satara |

### `tbl_workers`
| Column | Type | Notes |
| --- | --- | --- |
| `worker_id` | `INT` (PK, Auto Increment) | Worker identifier |
| `name` | `VARCHAR(100)` | Worker full name |
| `mobile` | `VARCHAR(20)` (Unique) | Login identifier & contact number |
| `password` | `VARCHAR(255)` | Hashed password (`password_hash` in PHP, `pbkdf2_sha256` in Python) |
| `age` | `INT` | Worker age |
| `gender` | `VARCHAR(20)` | `Male` or `Female` |
| `address` | `VARCHAR(255)` | Street / area address |
| `work_category_id` | `INT` (FK -> `tbl_category.category_id`) | Worker's primary skill |
| `location_id` | `INT` (FK -> `tbl_locations.location_id`) | Worker's city/location |
| `work_experience` | `INT` | Years of experience |

---

## Routes & Endpoints

| Method | Path | Auth Required | Purpose |
| --- | --- | --- | --- |
| `GET` | `/` or `/index.php` | No | Home page with search bar and category cards |
| `GET` | `/worker_category.php` | No | Worker results filtered by `category_id` and/or `location_id` |
| `GET` | `/aboutus.php` | No | About Us page |
| `GET` | `/contact.php` | No | Contact information page |
| `GET` | `/events.php` | No | Events page |
| `GET` | `/login.php` | No | Worker login page |
| `POST` | `/check_login.php` | No | Authenticates worker and starts session |
| `GET` | `/reg.php` | No | Worker registration page |
| `POST` | `/insert_worker.php` | No | Registers a new worker |
| `GET` | `/dashboard.php` | Yes | Worker dashboard |
| `GET` | `/worker_profile.php` | Yes | View/edit worker profile |
| `POST` | `/update_profile.php` | Yes | Saves profile changes for the logged-in worker |
| `GET` | `/logout.php` | No | Destroys active session and redirects |
| `POST` | `/chatbot.php` | No | JSON endpoint for the Worker Assistant chatbot |

---

## How to Run

### Quick Start (Windows — `run.bat`)

Clone or pull the repository, then double-click `run.bat` or run it from PowerShell/CMD:

```powershell
git clone <your-repo-url>
cd WORKER-RECOMMENDATION-SYSTEM
.\run.bat
```

You can also pass a mode directly:

```powershell
.\run.bat python   # Instant launch using Python + SQLite
.\run.bat docker   # Launch PHP 8.2 + MySQL 8.0 via Docker Compose
.\run.bat pull     # Run git pull, then launch Python + SQLite
```

### Option 1: Python + SQLite (No XAMPP or Docker Required)

1. Ensure Python 3.10+ is installed.
2. Run:
   ```powershell
   python app.py
   ```
3. Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/).
   `database/wrs_mayu.db` is created and seeded automatically on first launch.

### Option 2: Docker (Load-Balanced PHP 8.2 + Nginx + Redis + MySQL 8.0)

1. Start **Docker Desktop**.
2. Run (optionally scaling `web` to multiple replicas):
   ```powershell
   docker compose up --build --scale web=3
   ```
3. Open [http://localhost:8080/](http://localhost:8080/) (or [http://localhost:8080/health](http://localhost:8080/health)).
   Nginx load-balances across all `web` replicas, Redis stores shared PHP sessions, and MySQL automatically imports `database/wrs_mayu.sql` on first startup.

### Option 3: XAMPP (Apache + MySQL)

1. Start **Apache** and **MySQL** in the XAMPP Control Panel.
2. Open [http://localhost/phpmyadmin](http://localhost/phpmyadmin) and import `database/wrs_mayu.sql`.
3. Copy the `wrs/` folder to `C:\xampp\htdocs\wrs` and open [http://localhost/wrs/index.php](http://localhost/wrs/index.php).

---

## Environment Variables

| Variable | Default | Used By | Description |
| --- | --- | --- | --- |
| `DB_HOST` | `localhost` | `wrs/connection.php` | MySQL host (`db` in Docker Compose) |
| `DB_USER` | `root` | `wrs/connection.php` | MySQL username (`wrs_user` in Docker Compose) |
| `DB_PASS` | `""` | `wrs/connection.php` | MySQL password (`wrs_pass` in Docker Compose) |
| `DB_NAME` | `wrs_mayu` | `wrs/connection.php` | MySQL database name |
| `DB_PORT` | `3306` | `wrs/connection.php` | MySQL port |
| `PORT` | `8000` | `app.py` | HTTP port for the Python + SQLite runner |

---

## Demo Credentials

Seeded worker accounts (for both `database/wrs_mayu.sql` and `app.py`):

* **Mobile**: `9876543210` (Rajesh Patil — Electrician, Kolhapur)
* **Mobile**: `9876543211` (Suresh Kulkarni — Plumber, Pune)
* **Mobile**: `9876543212` (Anita Deshmukh — Housekeeper, Mumbai)
* **Mobile**: `9876543213` (Vikram Jadhav — Carpenter, Kolhapur)
* **Password (all demo accounts)**: `password`

---

## Security & UI Improvements

* **CSRF Protection**: Anti-CSRF tokens (`security.php` / `app.py`) on login, registration, and profile update forms.
* **HTTP Security Headers**: `X-Frame-Options: SAMEORIGIN`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, and `Permissions-Policy` on all responses (and Nginx).
* **Rate Limiting**: Brute-force login throttling in `security.php`, `app.py`, and Nginx (`limit_req_zone` on `/check_login.php`).
* **Load Balancing & Shared Sessions**: Nginx upstream load balancer (`nginx/nginx.conf`) + Redis session store (`redis:7-alpine`) for horizontal `web` scaling.
* **SQL Injection & Password Hashing**: Parameterized queries (`mysqli_prepare` / `sqlite3`) and `password_hash()` / PBKDF2-SHA256.
* **Session & XSS Hardening**: Auth guards on protected routes, `HttpOnly` + `SameSite=Lax` cookies, and `htmlspecialchars` / `html.escape` output encoding.
* **Clean UI & Chatbot**: Responsive Bootstrap cards, modern auth/profile forms, and a floating Worker Assistant chatbot.

---

## Author

**Prathmesh** — GitHub: [@pamd005](https://github.com/pamd005)

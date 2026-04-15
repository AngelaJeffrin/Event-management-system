# Event Management System - Secure Web Development Project

**Author:** Angela Jeffrin | **Student ID: 25127624  | **Course:** MSc in Cybersecurity, NCI | **Module:** Secure Web Development

---

## Project Overview

This is a secure web application for managing events with role-based access control. The project demonstrates 5 critical security vulnerabilities and their fixes across two Git branches. Built with Flask (Python), MySQL database, and bcrypt for password hashing.

**GitHub Repository:** https://github.com/YOUR_USERNAME/event-management-system

| Branch | Purpose | Security Status |
|--------|---------|-----------------|
| **main** | Production-ready secure code | ✅ All 5 vulnerabilities fixed |
| **Vulnerable-code** | Educational demonstration | ❌ Contains intentional security flaws |

---

## Features & User Roles

The application supports full CRUD operations (Create, Read, Update, Delete) for events with three distinct user roles:

| Role | Permissions |
|------|-------------|
| **Admin** | Full control: create/delete any event, manage all users, change roles |
| **Organizer** | Create events, manage own events, view bookings for their events |
| **Regular User** | Browse events, book events, cancel own bookings |

**Default Login Credentials (both branches):**
- Admin: `admin` / `admin123`
- Organizer: `organizer1` / `organizer123`
- User: `user1` / `user123`

---

## The 5 Vulnerabilities (Vulnerable-code Branch Only)

| # | Vulnerability | Vulnerable Code | Impact |
|---|---------------|-----------------|--------|
| 1 | **SQL Injection** | String concatenation: `f"SELECT ... WHERE name='{username}'"` | Login bypass, data theft |
| 2 | **Weak Password Hashing** | MD5: `hashlib.md5(password).hexdigest()` | Passwords easily cracked |
| 3 | **Broken Access Control** | No role verification: `@login_required` only | Any user can access admin |
| 4 | **Missing CSRF** | No tokens in forms | Cross-site request forgery |
| 5 | **Session Fixation** | No `session.clear()` before login | Session hijacking |

---

## Security Fixes Implemented (main Branch)

| Vulnerability | Fix Applied | Code Example |
|---------------|-------------|---------------|
| SQL Injection | Parameterized queries | `cursor.execute("... WHERE name=%s", (username,))` |
| Weak Passwords | bcrypt with salt | `bcrypt.hashpw(password.encode(), bcrypt.gensalt())` |
| Broken Access | Role decorator | `@role_required(['admin'])` |
| Missing CSRF | Flask-WTF tokens | `{{ csrf_token() }}` in all POST forms |
| Session Fixation | Regenerate session | `session.clear()` before setting user ID |

---

## Technology Stack & Justification

| Component | Technology | Security Rationale |
|-----------|------------|-------------------|
| Backend | Flask 3.1.3 | Built-in session management, CSRF support |
| Database | MySQL 8.0 | ACID compliance, prepared statement support |
| Password Hashing | bcrypt 5.0.0 | Adaptive algorithm, salt included, slow by design |
| CSRF Protection | Flask-WTF | Token-based request validation |
| SAST Testing | Bandit | Python-specific security scanning |

---

## Installation & Setup

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/event-management-system.git
cd event-management-system

# For secure version (recommended)
git checkout main

# For vulnerable version (educational only)
git checkout Vulnerable-code

# Install dependencies
pip install -r requirements.txt

# Setup database (MySQL must be running)
python setup_db.py

# Run the application
python app.py

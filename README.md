# 🔐 Secure Event Management System

A Flask-based web application for managing events with role-based access control, demonstrating secure coding practices by comparing vulnerable vs fixed code.

## 📋 Project Overview

This project demonstrates **5 critical web vulnerabilities** and their fixes through two separate Git branches:

| Branch | Purpose | Security Status |
|--------|---------|-----------------|
| [`main`](https://github.com/YOUR_USERNAME/event-management-system/tree/main) | Production-ready secure code | ✅ **All vulnerabilities fixed** |
| [`Vulnerable-code`](https://github.com/YOUR_USERNAME/event-management-system/tree/Vulnerable-code) | Educational demonstration | ❌ **Contains 5 intentional vulnerabilities** |

### Why Two Branches?

This project is designed for **security education and assessment**. By comparing the two branches, you can:
- Understand how each vulnerability works
- See exactly how to fix each vulnerability
- Test exploitation techniques safely
- Learn secure coding practices

---

## 🚀 Features

### Functional Features
- **User Registration & Authentication** – Sign up and login securely
- **Three User Roles** – Admin, Organizer, Regular User
- **Event Management** – Create, read, update, delete events
- **Booking System** – Book and cancel event registrations
- **User Management** – Admin can change user roles
- **Role-Based Access** – Different permissions for each role

### Security Features (main branch)
- ✅ SQL Injection prevention (parameterized queries)
- ✅ bcrypt password hashing with salt
- ✅ Role-based access control (`@role_required`)
- ✅ CSRF protection (Flask-WTF tokens)
- ✅ Session fixation prevention (`session.clear()`)
- ✅ XSS prevention (Jinja2 auto-escaping)
- ✅ Input validation
- ✅ Generic error messages (no information leakage)

---

## 🎯 The 5 Vulnerabilities (Present in Vulnerable-code branch)

| # | Vulnerability | Description | Impact |
|---|---------------|-------------|--------|
| **1** | **SQL Injection** | String concatenation in database queries | Attackers can bypass login, view/delete all data |
| **2** | **Weak Password Hashing** | MD5 hashing (no salt, cryptographically broken) | Passwords can be cracked quickly if database breached |
| **3** | **Broken Access Control** | No role verification | Any user can access admin functions |
| **4** | **Missing CSRF Protection** | No tokens on forms | Cross-site request forgery attacks possible |
| **5** | **Session Fixation** | No session regeneration on login | Attackers can hijack user sessions |

### How to Test These Vulnerabilities

| Vulnerability | Test on Vulnerable-code branch | Expected Result |
|---------------|-------------------------------|-----------------|
| SQL Injection | Login with username: `' OR '1'='1' --` | Login bypassed |
| Broken Access | Login as user, go to `/admin/users` | Access granted (should be denied) |
| Session Fixation | Check session ID before/after login | Same session ID |

---

## 🛠️ Technology Stack

| Component | Technology | Security Purpose |
|-----------|------------|------------------|
| **Backend** | Flask 3.1.3 | Lightweight web framework |
| **Database** | MySQL 8.0 | Relational database with ACID compliance |
| **Password Hashing** | bcrypt 5.0.0 (main) / MD5 (vulnerable) | Strong vs weak hashing comparison |
| **CSRF Protection** | Flask-WTF (main) / None (vulnerable) | Token-based request validation |
| **Template Engine** | Jinja2 | Auto-escaping prevents XSS |
| **SAST Tool** | Bandit | Static application security testing |

---

## 📥 Installation

### Prerequisites
- Python 3.8+
- MySQL 8.0
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/event-management-system.git
cd event-management-system

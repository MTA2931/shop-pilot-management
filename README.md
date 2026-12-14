# ShopPilot Management

## Project Overview

ShopPilot Management is a comprehensive web application for managing independently hosted ShopPilot stores. It serves as a centralized administration platform where authorized administrators can manage store registrations, hosting information, backups, activities, and administrator accounts.

## Architecture

- Flask Application Factory pattern for proper separation of concerns
- SQLite database with SQLAlchemy ORM
- Flask-Login for authentication
- Flask-WTF with CSRF protection
- Jinja2 templates with Vazirmatn Persian font
- Vanilla JavaScript (no frontend frameworks)
- CSS3 with dark/light theme switching

## Directory Structure

```
shop-pilot-management/
├── app/
│   ├── __init__.py          # Application factory
│   ├── config.py            # Configuration classes
│   ├── extensions.py        # db, login, csrf initialization
│   ├── models/             # Database models (User, Shop, Hosting, etc.)
│   ├── services/           # Business logic services
│   ├── routes/             # Flask blueprints
│   ├── static/             # CSS, JS, images
│   └── templates/          # HTML templates (Jinja2)
├── instance/                # SQLite database (management.db)
├── migrations/              # Database migrations
├── tests/                  # Test directory
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variables
├── .gitignore              # Git ignore rules
├── run.py                  # Application entry point
└── README.md               # This file
"""
SE ProjectHub - Application Configuration
------------------------------------------
This file defines system-wide configuration settings for Flask, Flask-SQLAlchemy, and Flask-WTF.
Software Engineering Principle: Separation of Configuration from Code.
"""

import os
from datetime import timedelta

# Define base directory of the project
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    """
    Base configuration class with security, session, CSRF, and database settings.
    """
    # Secret Key used to cryptographically sign session cookies and CSRF tokens.
    SECRET_KEY = os.environ.get('SECRET_KEY', 'se-projecthub-academic-secret-key-2026')

    # SQLite Database URI: stored locally in the 'instance' folder
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'se_projecthub.db')}"
    )

    # Disable modification tracking to save system memory and overhead
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Security: Session cookie hardening
    SESSION_COOKIE_HTTPONLY = True        # Prevents client-side scripts from reading session cookies (XSS protection)
    SESSION_COOKIE_SAMESITE = 'Lax'       # Mitigates Cross-Site Request Forgery (CSRF)
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)  # Auto-expire idle sessions after 8 hours

    # Security: CSRF Protection
    WTF_CSRF_ENABLED = True               # Enforce CSRF tokens on all POST/PUT/PATCH/DELETE requests
    WTF_CSRF_TIME_LIMIT = 3600            # CSRF token validity limit in seconds (1 hour)

    # Academic Project Metadata
    PROJECT_NAME = "SE ProjectHub"
    PROJECT_VERSION = "1.0.0 (Academic Edition)"
    ACADEMIC_YEAR = "2026"

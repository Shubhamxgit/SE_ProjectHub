"""
SE ProjectHub - Step 1 Verification and Security Test Suite
-----------------------------------------------------------
Tests the foundational application factory, security configuration,
SQLite foreign key activation, and blueprint routing.
"""

import pytest
from app import create_app, db
from app.blueprints.auth.utils import hash_password, verify_password
from config import Config
from sqlalchemy import text

class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    SECRET_KEY = 'test-secret-key-for-unit-testing'

@pytest.fixture
def client():
    """
    Test fixture to initialize a temporary test client.
    """
    app = create_app(TestConfig)
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client

def test_app_factory_and_home(client):
    """
    Verifies that the Flask Application Factory initializes and renders the dashboard.
    """
    response = client.get('/')
    assert response.status_code == 200
    assert b"SE ProjectHub" in response.data
    assert b"STEP 1 COMPLETE" in response.data

def test_security_configurations():
    """
    Verifies security configurations for session protection and XSS/CSRF mitigation.
    """
    app = create_app(TestConfig)
    assert app.config['SESSION_COOKIE_HTTPONLY'] is True
    assert app.config['SESSION_COOKIE_SAMESITE'] == 'Lax'
    assert app.config['SECRET_KEY'] == 'test-secret-key-for-unit-testing'

def test_sqlite_foreign_key_enforcement(client):
    """
    Verifies that SQLite foreign keys pragma is active (returns 1).
    """
    with client.application.app_context():
        # Execute raw query to inspect foreign keys pragma
        result = db.session.execute(text("PRAGMA foreign_keys;")).scalar()
        assert result == 1, "SQLite foreign keys pragma should be ON (1)"

def test_password_hashing_security():
    """
    Verifies that password hashing produces valid hashes and verifies securely.
    """
    raw_password = "SecureCollegePassword2026!"
    hashed = hash_password(raw_password)
    
    assert hashed != raw_password
    assert verify_password(raw_password, hashed) is True
    assert verify_password("WrongPassword123", hashed) is False

def test_blueprint_routes_accessible(client):
    """
    Verifies that all modular blueprint routes are registered and respond with 200 OK.
    """
    endpoints = [
        '/',
        '/auth/login',
        '/auth/register',
        '/projects/',
        '/requirements/',
        '/tasks/',
        '/sprints/',
        '/risks/',
        '/qa/',
        '/reports/'
    ]
    for url in endpoints:
        response = client.get(url)
        # Endpoints respond with 200 (public/placeholder) or 302 (redirect to login for protected routes)
        assert response.status_code in [200, 302], f"Endpoint {url} failed with status {response.status_code}"

def test_custom_404_error_handler(client):
    """
    Verifies that non-existent routes return the custom 404 template with status code 404.
    """
    response = client.get('/this-route-does-not-exist')
    assert response.status_code == 404
    assert b"Resource Not Found" in response.data


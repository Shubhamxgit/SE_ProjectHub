"""
SE ProjectHub - Step 2 Security Enhancement Test Suite
------------------------------------------------------
Verifies the following security controls:
1. Public registration restricted strictly to Student accounts.
2. Faculty accounts created exclusively via Administrator controls (Web & CLI).
3. Minimum password length enforced at >= 8 characters.
4. CSRF protection enforces valid tokens on state-changing requests.
5. Project ownership & membership authorization prevents bypass attempts.
6. Sensitive password hashes are never exposed in responses or serializations.
"""

import re
import pytest
from app import create_app, db
from app.models import User, Project, ProjectMember
from config import Config

class SecurityTestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False  # Disabled by default; tested explicitly in CSRF test cases
    SECRET_KEY = 'security-test-key-2026'

class CsrfEnforcedConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = True   # CSRF explicitly enabled to test token enforcement
    SECRET_KEY = 'csrf-enforced-key-2026'

@pytest.fixture
def app():
    application = create_app(SecurityTestConfig)
    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def csrf_client():
    application = create_app(CsrfEnforcedConfig)
    with application.app_context():
        db.create_all()
        with application.test_client() as c:
            yield c
        db.session.remove()
        db.drop_all()

@pytest.fixture
def populated_db(app):
    """Seed test database with student, faculty, and admin accounts."""
    with app.app_context():
        admin = User(full_name="Admin Boss", email="admin@college.edu", role="admin")
        admin.set_password("AdminPass2026!")

        faculty = User(full_name="Prof. Turing", email="turing@college.edu", role="faculty")
        faculty.set_password("FacultyPass2026!")

        student1 = User(full_name="Student One", email="student1@college.edu", role="student")
        student1.set_password("Student1Pass!")

        student2 = User(full_name="Student Two", email="student2@college.edu", role="student")
        student2.set_password("Student2Pass!")

        db.session.add_all([admin, faculty, student1, student2])
        db.session.commit()

        project = Project(
            title="Private Research Project",
            domain="Cybersecurity",
            created_by=student1.id
        )
        db.session.add(project)
        db.session.commit()

        return {
            'admin_id': admin.id,
            'faculty_id': faculty.id,
            'student1_id': student1.id,
            'student2_id': student2.id,
            'project_id': project.id
        }


# ============================================================
# 1. PUBLIC REGISTRATION: STRICTLY STUDENT ONLY
# ============================================================

def test_public_registration_rejects_faculty_role(client):
    """
    Verifies that attempting to register with role='faculty' via the
    public registration form is blocked with HTTP 403.
    """
    response = client.post('/auth/register', data={
        'full_name': 'Fake Professor',
        'email': 'fakeprof@college.edu',
        'password': 'SecurePassword2026!',
        'confirm_password': 'SecurePassword2026!',
        'role': 'faculty'
    })

    assert response.status_code == 403
    assert b"Public registration is restricted to Student accounts" in response.data


def test_public_registration_always_sets_student_role(client, app):
    """
    Verifies that public registration assigns role='student' by default.
    """
    response = client.post('/auth/register', data={
        'full_name': 'Legit Student',
        'email': 'legit.student@college.edu',
        'password': 'StudentPassword2026!',
        'confirm_password': 'StudentPassword2026!'
    }, follow_redirects=True)

    assert response.status_code == 200
    with app.app_context():
        user = User.query.filter_by(email='legit.student@college.edu').first()
        assert user is not None
        assert user.role == 'student'


# ============================================================
# 2. FACULTY CREATION VIA ADMIN CONTROLS
# ============================================================

def test_admin_can_provision_faculty(client, populated_db, app):
    """
    Verifies that an authenticated Administrator can provision a Faculty Guide.
    """
    # Log in as Admin
    client.post('/auth/login', data={
        'email': 'admin@college.edu',
        'password': 'AdminPass2026!'
    })

    # Post to admin faculty creation endpoint
    response = client.post('/auth/admin/create-faculty', data={
        'full_name': 'Dr. Grace Hopper',
        'email': 'hopper@college.edu',
        'password': 'HopperPass2026!',
        'confirm_password': 'HopperPass2026!'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"provisioned successfully" in response.data

    with app.app_context():
        faculty = User.query.filter_by(email='hopper@college.edu').first()
        assert faculty is not None
        assert faculty.role == 'faculty'
        assert faculty.check_password('HopperPass2026!') is True


def test_student_cannot_access_faculty_provisioning(client, populated_db):
    """
    Verifies that a student user receives HTTP 403 when trying to access
    the admin faculty creation endpoint.
    """
    # Log in as Student
    client.post('/auth/login', data={
        'email': 'student1@college.edu',
        'password': 'Student1Pass!'
    })

    response = client.get('/auth/admin/create-faculty')
    assert response.status_code == 403


def test_unauthenticated_cannot_access_faculty_provisioning(client):
    """
    Verifies unauthenticated visitors are redirected to login.
    """
    response = client.get('/auth/admin/create-faculty')
    assert response.status_code == 302
    assert '/auth/login' in response.headers['Location']


def test_cli_create_faculty_command(app):
    """
    Verifies that the administrator CLI command 'create-faculty' works.
    """
    runner = app.test_cli_runner()
    result = runner.invoke(args=[
        'create-faculty',
        '--name', 'Dr. Donald Knuth',
        '--email', 'knuth@college.edu',
        '--password', 'TeXRules1234!'
    ])

    assert result.exit_code == 0
    assert "Faculty Guide account created" in result.output

    with app.app_context():
        user = User.query.filter_by(email='knuth@college.edu').first()
        assert user is not None
        assert user.role == 'faculty'
        assert user.check_password('TeXRules1234!') is True


# ============================================================
# 3. PASSWORD MINIMUM LENGTH (8 CHARACTERS)
# ============================================================

def test_password_shorter_than_8_chars_rejected(client):
    """Verifies that 7 characters is rejected."""
    response = client.post('/auth/register', data={
        'full_name': 'Short Password',
        'email': 'short@college.edu',
        'password': 'Pass12!',  # 7 characters
        'confirm_password': 'Pass12!'
    })

    assert response.status_code == 400
    assert b"at least 8 characters long" in response.data


def test_password_8_chars_accepted(client, app):
    """Verifies that exactly 8 characters is accepted."""
    response = client.post('/auth/register', data={
        'full_name': 'Eight Chars',
        'email': 'eight@college.edu',
        'password': 'Pass123!',  # 8 characters
        'confirm_password': 'Pass123!'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Registration successful" in response.data


# ============================================================
# 4. CSRF PROTECTION TESTS
# ============================================================

def test_csrf_protection_rejects_missing_token(csrf_client):
    """
    When WTF_CSRF_ENABLED=True, submitting a POST without a CSRF token
    must be rejected with HTTP 400 Bad Request.
    """
    response = csrf_client.post('/auth/login', data={
        'email': 'any@college.edu',
        'password': 'SomePassword123!'
    })

    assert response.status_code == 400
    assert b"CSRF token missing" in response.data or b"Validation Failed" in response.data


def test_csrf_protection_accepts_valid_token(csrf_client):
    """
    When WTF_CSRF_ENABLED=True, extracting the valid CSRF token from the form
    and posting it allows the request to be processed.
    """
    # 1. Fetch login form to obtain CSRF token
    get_resp = csrf_client.get('/auth/login')
    assert get_resp.status_code == 200

    match = re.search(r'name="csrf_token"\s+value="([^"]+)"', get_resp.data.decode('utf-8'))
    assert match is not None, "CSRF token input field must be present in HTML form"
    csrf_token = match.group(1)

    # 2. Submit with extracted valid CSRF token
    post_resp = csrf_client.post('/auth/login', data={
        'csrf_token': csrf_token,
        'email': 'unregistered@college.edu',
        'password': 'SomePassword123!'
    })

    # Should pass CSRF check and proceed to auth verification (401 because user not found)
    assert post_resp.status_code == 401
    assert b"Invalid email or password" in post_resp.data


# ============================================================
# 5. PROJECT AUTHORIZATION BYPASS PREVENTION
# ============================================================

def test_project_access_blocks_non_member_student(client, populated_db):
    """
    Student 2 must not be able to view Student 1's project.
    """
    # Log in as Student 2
    client.post('/auth/login', data={
        'email': 'student2@college.edu',
        'password': 'Student2Pass!'
    })

    response = client.get(f"/projects/{populated_db['project_id']}")
    assert response.status_code == 403
    assert b"Access Denied" in response.data or b"Forbidden" in response.data


def test_project_access_blocks_unassigned_faculty(client, populated_db):
    """
    A faculty guide who is not assigned to a project cannot access its private details.
    """
    client.post('/auth/login', data={
        'email': 'turing@college.edu',
        'password': 'FacultyPass2026!'
    })

    response = client.get(f"/projects/{populated_db['project_id']}")
    assert response.status_code == 403


def test_project_access_invalid_id_returns_404(client, populated_db):
    """
    Negative or non-existent project IDs return 404 rather than unhandled errors.
    """
    client.post('/auth/login', data={
        'email': 'student1@college.edu',
        'password': 'Student1Pass!'
    })

    assert client.get('/projects/99999').status_code == 404


def test_tampered_session_rejected(client, populated_db):
    """
    If a session has an invalid/spoofed user_id that does not exist in the database,
    the user is redirected to login and the session is cleared.
    """
    with client.session_transaction() as sess:
        sess['user_id'] = 999999  # Spoofed user ID
        sess['user_role'] = 'student'

    response = client.get(f"/projects/{populated_db['project_id']}", follow_redirects=True)
    assert response.status_code == 200
    assert b"Sign In" in response.data


# ============================================================
# 6. SENSITIVE DATA LEAKAGE: ZERO PASSWORD HASH EXPOSURE
# ============================================================

def test_password_hashes_never_leaked_in_responses(client, populated_db):
    """
    Verifies that password hash substrings (e.g. 'scrypt:') are never rendered
    in any HTML page or JSON response.
    """
    # Log in as student 1
    client.post('/auth/login', data={
        'email': 'student1@college.edu',
        'password': 'Student1Pass!'
    })

    urls = [
        '/',
        '/auth/login',
        '/auth/register',
        '/projects/',
        f"/projects/{populated_db['project_id']}"
    ]

    for url in urls:
        resp = client.get(url)
        content = resp.data.decode('utf-8', errors='ignore')
        assert 'scrypt:' not in content, f"Password hash leaked in {url}!"
        assert 'pbkdf2:' not in content, f"Password hash leaked in {url}!"
        assert '$2b$' not in content, f"Password hash leaked in {url}!"


def test_user_to_dict_omits_password_hash(app):
    """
    Verifies that User.to_dict() dictionary representation does not contain 'password_hash'.
    """
    with app.app_context():
        user = User(full_name="Test User", email="test@college.edu", role="student")
        user.set_password("SecretPass123!")
        
        user_dict = user.to_dict()
        assert 'password_hash' not in user_dict
        assert 'password' not in user_dict
        assert user_dict['email'] == 'test@college.edu'


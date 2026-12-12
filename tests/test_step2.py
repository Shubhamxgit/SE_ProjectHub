"""
SE ProjectHub - Step 2 Automated Test Suite
-------------------------------------------
Tests:
1. User registration (success, validation failures)
2. Duplicate registration prevention (unique email constraint)
3. User login (valid credentials, wrong password, non-existent user)
4. User logout and session destruction
5. Role-Based Access Control (RBAC) (faculty vs student access)
6. Project ownership and unauthorized project access protection
7. Database relationships and foreign key cascades
"""

import pytest
from app import create_app, db
from app.models import User, Project, ProjectMember
from config import Config

class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    SECRET_KEY = 'test-secret-key-step-2'

@pytest.fixture
def app():
    """Create and configure a clean app instance for each test."""
    application = create_app(TestConfig)
    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    """Test client."""
    return app.test_client()

@pytest.fixture
def sample_users(app):
    """Creates sample student and faculty users for tests."""
    with app.app_context():
        student = User(full_name="Alice Student", email="alice@college.edu", role="student")
        student.set_password("StudentPass123!")
        
        faculty = User(full_name="Dr. Smith", email="smith@college.edu", role="faculty")
        faculty.set_password("FacultyPass123!")

        other_student = User(full_name="Bob Other", email="bob@college.edu", role="student")
        other_student.set_password("BobPass123!")

        db.session.add_all([student, faculty, other_student])
        db.session.commit()

        return {
            'student_id': student.id,
            'faculty_id': faculty.id,
            'other_student_id': other_student.id
        }


# ==========================================
# 1. REGISTRATION TESTS
# ==========================================

def test_successful_registration(client, app):
    """Verifies that a user can register with valid details."""
    response = client.post('/auth/register', data={
        'full_name': 'John Doe',
        'email': 'john.doe@college.edu',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'role': 'student'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Registration successful" in response.data

    with app.app_context():
        user = User.query.filter_by(email='john.doe@college.edu').first()
        assert user is not None
        assert user.full_name == 'John Doe'
        assert user.role == 'student'
        assert user.check_password('Password123!') is True


def test_duplicate_registration_prevented(client, sample_users):
    """Verifies that duplicate email registration is rejected."""
    response = client.post('/auth/register', data={
        'full_name': 'Alice Imposter',
        'email': 'alice@college.edu',  # Already exists in sample_users
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'role': 'student'
    })

    assert response.status_code == 409
    assert b"already registered" in response.data


def test_registration_validation_mismatched_passwords(client):
    """Verifies rejection when password confirmation does not match."""
    response = client.post('/auth/register', data={
        'full_name': 'Charlie Brown',
        'email': 'charlie@college.edu',
        'password': 'Password123!',
        'confirm_password': 'DifferentPassword!',
        'role': 'student'
    })

    assert response.status_code == 400
    assert b"Passwords do not match" in response.data


def test_registration_validation_short_password(client):
    """Verifies rejection when password is shorter than 8 characters."""
    response = client.post('/auth/register', data={
        'full_name': 'David Short',
        'email': 'david@college.edu',
        'password': 'Pass12!',  # 7 chars
        'confirm_password': 'Pass12!',
        'role': 'student'
    })

    assert response.status_code == 400
    assert b"at least 8 characters long" in response.data


# ==========================================
# 2. LOGIN & LOGOUT TESTS
# ==========================================

def test_valid_login_sets_session(client, sample_users):
    """Verifies that valid credentials create a secure session."""
    response = client.post('/auth/login', data={
        'email': 'alice@college.edu',
        'password': 'StudentPass123!'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Welcome back, Alice Student" in response.data

    # Check session variables
    with client.session_transaction() as sess:
        assert sess['user_id'] == sample_users['student_id']
        assert sess['user_role'] == 'student'
        assert sess['user_name'] == 'Alice Student'


def test_invalid_login_wrong_password(client, sample_users):
    """Verifies that an incorrect password fails authentication."""
    response = client.post('/auth/login', data={
        'email': 'alice@college.edu',
        'password': 'WrongPassword999!'
    })

    assert response.status_code == 401
    assert b"Invalid email or password" in response.data

    with client.session_transaction() as sess:
        assert 'user_id' not in sess


def test_invalid_login_nonexistent_email(client):
    """Verifies that an unregistered email fails authentication."""
    response = client.post('/auth/login', data={
        'email': 'nonexistent@college.edu',
        'password': 'SomePassword123!'
    })

    assert response.status_code == 401
    assert b"Invalid email or password" in response.data


def test_logout_clears_session(client, sample_users):
    """Verifies that logout completely destroys the session."""
    # First, log in
    client.post('/auth/login', data={
        'email': 'alice@college.edu',
        'password': 'StudentPass123!'
    })

    # Next, logout
    response = client.get('/auth/logout', follow_redirects=True)
    assert response.status_code == 200
    assert b"logged out successfully" in response.data

    with client.session_transaction() as sess:
        assert 'user_id' not in sess


# ==========================================
# 3. ROLE-BASED ACCESS CONTROL (RBAC) TESTS
# ==========================================

def test_faculty_role_restriction_blocks_student(client, sample_users):
    """Verifies that a student user is blocked (403) from accessing faculty-only routes."""
    # Log in as a Student
    client.post('/auth/login', data={
        'email': 'alice@college.edu',
        'password': 'StudentPass123!'
    })

    # Attempt to visit faculty route
    response = client.get('/projects/faculty/evaluation')
    assert response.status_code == 403
    assert b"Access Denied" in response.data or b"Forbidden" in response.data


def test_faculty_role_restriction_permits_faculty(client, sample_users):
    """Verifies that a faculty user can access faculty-only routes."""
    # Log in as Faculty
    client.post('/auth/login', data={
        'email': 'smith@college.edu',
        'password': 'FacultyPass123!'
    })

    response = client.get('/projects/faculty/evaluation')
    assert response.status_code == 200
    assert b"Faculty Evaluation" in response.data


# ==========================================
# 4. PROJECT OWNERSHIP & MEMBERSHIP TESTS
# ==========================================

def test_unauthorized_project_access_blocked(client, app, sample_users):
    """
    Verifies that a student cannot view or access a project
    they do not own and are not an assigned team member of.
    """
    # Create project owned by Alice
    with app.app_context():
        project = Project(
            title="SE ProjectHub Capstone",
            domain="Software Engineering",
            created_by=sample_users['student_id']
        )
        db.session.add(project)
        db.session.commit()
        project_id = project.id

    # Log in as Bob (who is NOT a member of Alice's project)
    client.post('/auth/login', data={
        'email': 'bob@college.edu',
        'password': 'BobPass123!'
    })

    # Bob attempts to view Alice's project
    response = client.get(f'/projects/{project_id}')
    assert response.status_code == 403
    assert b"Access Denied" in response.data or b"Forbidden" in response.data


def test_authorized_project_access_for_owner_and_member(client, app, sample_users):
    """
    Verifies that the project creator and assigned team members can view the project.
    """
    with app.app_context():
        project = Project(
            title="AI Diagnostic Assistant",
            domain="Healthcare AI",
            created_by=sample_users['student_id']
        )
        db.session.add(project)
        db.session.commit()

        # Add Bob as a member
        member = ProjectMember(
            project_id=project.id,
            user_id=sample_users['other_student_id'],
            project_role="Developer"
        )
        db.session.add(member)
        db.session.commit()
        project_id = project.id

    # 1. Test Alice (Owner) access
    client.post('/auth/login', data={
        'email': 'alice@college.edu',
        'password': 'StudentPass123!'
    })
    response = client.get(f'/projects/{project_id}')
    assert response.status_code == 200
    assert b"AI Diagnostic Assistant" in response.data

    # 2. Test Bob (Assigned Member) access
    client.get('/auth/logout')
    client.post('/auth/login', data={
        'email': 'bob@college.edu',
        'password': 'BobPass123!'
    })
    response_bob = client.get(f'/projects/{project_id}')
    assert response_bob.status_code == 200
    assert b"AI Diagnostic Assistant" in response_bob.data


def test_project_member_unique_constraint(app, sample_users):
    """
    Verifies that the database prevents adding the same user
    multiple times to the same project.
    """
    with app.app_context():
        project = Project(
            title="Database Test Project",
            domain="Testing",
            created_by=sample_users['student_id']
        )
        db.session.add(project)
        db.session.commit()

        member1 = ProjectMember(
            project_id=project.id,
            user_id=sample_users['other_student_id'],
            project_role="Developer"
        )
        db.session.add(member1)
        db.session.commit()

        # Attempt to add duplicate membership
        member2 = ProjectMember(
            project_id=project.id,
            user_id=sample_users['other_student_id'],
            project_role="Tester"
        )
        db.session.add(member2)
        with pytest.raises(Exception):  # IntegrityError or OperationalError
            db.session.commit()
        db.session.rollback()

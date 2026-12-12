"""
SE ProjectHub - Requirements Management Test Suite (Module 4)
-------------------------------------------------------------
Tests:
1. Create functional and non-functional requirements with auto-generated codes (REQ-001...)
2. Verify MoSCoW priority values and category classification
3. Edit requirement fields (title, description, priority, status)
4. Delete requirements – lead only
5. Validation: title too short, missing description
6. Authorization: non-member blocked, non-lead cannot delete
7. Unique REQ codes within a project
"""

import pytest
from app import create_app, db
from app.models import User, Project, ProjectMember, Requirement
from config import Config


class Step4ReqConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    SECRET_KEY = 'req-test-secret-2026'


@pytest.fixture
def app():
    application = create_app(Step4ReqConfig)
    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def setup(app):
    """Create a lead student, a developer member, an outsider, and a project."""
    with app.app_context():
        lead = User(full_name="Lead User", email="lead@college.edu", role="student")
        lead.set_password("LeadPass123!")

        dev = User(full_name="Dev User", email="dev@college.edu", role="student")
        dev.set_password("DevPass123!")

        outsider = User(full_name="Outsider", email="out@college.edu", role="student")
        outsider.set_password("OutPass123!")

        db.session.add_all([lead, dev, outsider])
        db.session.commit()

        project = Project(
            title="Requirements Test Project",
            domain="Web",
            description="Test project for requirements module",
            objectives="Test all requirement features",
            status="Planning",
            created_by=lead.id
        )
        db.session.add(project)
        db.session.commit()

        # Add dev as a Developer member
        mem = ProjectMember(project_id=project.id, user_id=dev.id, project_role="Developer")
        db.session.add(mem)
        db.session.commit()

        return {
            'lead_id': lead.id,
            'dev_id': dev.id,
            'outsider_id': outsider.id,
            'project_id': project.id
        }


def login(client, email, password):
    return client.post('/auth/login', data={'email': email, 'password': password},
                       follow_redirects=True)


def set_active_project(client, project_id):
    """Set the active project via URL query parameter (triggers session storage)."""
    client.get(f'/requirements/?project_id={project_id}', follow_redirects=False)


# =============================================================
# 1. CREATE REQUIREMENT TESTS
# =============================================================

def test_create_functional_requirement(client, setup, app):
    """Lead can create a functional requirement; auto-code REQ-001 is assigned."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/requirements/?project_id={setup["project_id"]}')

    resp = client.post('/requirements/create', data={
        'project_id': setup['project_id'],
        'title': 'User Login Functionality',
        'description': 'The system shall allow users to login with email and password.',
        'category': 'Functional',
        'priority': 'Must Have',
        'status': 'Draft'
    }, follow_redirects=True)

    assert resp.status_code == 200
    with app.app_context():
        req = Requirement.query.filter_by(project_id=setup['project_id']).first()
        assert req is not None
        assert req.req_code == 'REQ-001'
        assert req.category == 'Functional'
        assert req.priority == 'Must Have'
        assert req.status == 'Draft'


def test_create_nonfunctional_requirement(client, setup, app):
    """Lead can create a non-functional requirement with 'Should Have' priority."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/requirements/?project_id={setup["project_id"]}')

    resp = client.post('/requirements/create', data={
        'title': 'System Response Time',
        'description': 'The system shall respond within 2 seconds under normal load.',
        'category': 'Non-Functional',
        'priority': 'Should Have',
        'status': 'Draft'
    }, follow_redirects=True)

    assert resp.status_code == 200
    with app.app_context():
        req = Requirement.query.filter_by(category='Non-Functional').first()
        assert req is not None
        assert req.priority == 'Should Have'


def test_unique_req_codes_sequential(client, setup, app):
    """Creating multiple requirements generates sequential codes REQ-001, REQ-002."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/requirements/?project_id={setup["project_id"]}')

    for i in range(3):
        client.post('/requirements/create', data={
            'title': f'Requirement Number {i+1}',
            'description': 'A detailed description of this requirement.',
            'category': 'Functional',
            'priority': 'Must Have',
            'status': 'Draft'
        }, follow_redirects=True)

    with app.app_context():
        reqs = Requirement.query.filter_by(project_id=setup['project_id']).order_by(Requirement.id).all()
        codes = [r.req_code for r in reqs]
        assert codes == ['REQ-001', 'REQ-002', 'REQ-003']


def test_all_moscow_priorities_accepted(client, setup, app):
    """All four MoSCoW priority values are accepted by the create route."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/requirements/?project_id={setup["project_id"]}')

    priorities = ['Must Have', 'Should Have', 'Could Have', "Won't Have"]
    for p in priorities:
        client.post('/requirements/create', data={
            'title': f'Req with priority {p}',
            'description': 'Detailed description for priority testing.',
            'category': 'Functional',
            'priority': p,
            'status': 'Draft'
        }, follow_redirects=True)

    with app.app_context():
        reqs = Requirement.query.filter_by(project_id=setup['project_id']).all()
        saved_priorities = [r.priority for r in reqs]
        for p in priorities:
            assert p in saved_priorities


# =============================================================
# 2. VALIDATION TESTS
# =============================================================

def test_create_requirement_title_too_short(client, setup):
    """Title shorter than 3 characters is rejected with 400."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/requirements/?project_id={setup["project_id"]}')

    resp = client.post('/requirements/create', data={
        'title': 'AB',
        'description': 'Valid description here.',
        'category': 'Functional',
        'priority': 'Must Have',
        'status': 'Draft'
    })
    assert resp.status_code == 400


def test_create_requirement_missing_description(client, setup):
    """Empty description is rejected with 400."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/requirements/?project_id={setup["project_id"]}')

    resp = client.post('/requirements/create', data={
        'title': 'Valid Requirement Title',
        'description': '',
        'category': 'Functional',
        'priority': 'Must Have',
        'status': 'Draft'
    })
    assert resp.status_code == 400


# =============================================================
# 3. EDIT REQUIREMENT TESTS
# =============================================================

def test_edit_requirement_lead_success(client, setup, app):
    """Lead can successfully edit a requirement's title, priority, and status."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/requirements/?project_id={setup["project_id"]}')

    # Create a requirement first
    client.post('/requirements/create', data={
        'title': 'Original Title',
        'description': 'Original description.',
        'category': 'Functional',
        'priority': 'Must Have',
        'status': 'Draft'
    }, follow_redirects=True)

    with app.app_context():
        req = Requirement.query.filter_by(project_id=setup['project_id']).first()
        req_id = req.id

    resp = client.post(f'/requirements/{req_id}/edit', data={
        'title': 'Updated Title After Edit',
        'description': 'Updated detailed description.',
        'category': 'Functional',
        'priority': 'Should Have',
        'status': 'Approved'
    }, follow_redirects=True)

    assert resp.status_code == 200
    with app.app_context():
        updated = db.session.get(Requirement, req_id)
        assert updated.title == 'Updated Title After Edit'
        assert updated.priority == 'Should Have'
        assert updated.status == 'Approved'


def test_edit_requirement_validation_short_title(client, setup, app):
    """Edit with a title shorter than 3 chars is rejected with 400."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/requirements/?project_id={setup["project_id"]}')

    client.post('/requirements/create', data={
        'title': 'Valid Title', 'description': 'Desc.', 'category': 'Functional',
        'priority': 'Must Have', 'status': 'Draft'
    }, follow_redirects=True)

    with app.app_context():
        req_id = Requirement.query.first().id

    resp = client.post(f'/requirements/{req_id}/edit', data={
        'title': 'XY',
        'description': 'Updated description.',
        'category': 'Functional',
        'priority': 'Must Have',
        'status': 'Draft'
    })
    assert resp.status_code == 400


# =============================================================
# 4. DELETE REQUIREMENT TESTS
# =============================================================

def test_delete_requirement_lead_success(client, setup, app):
    """Project lead can delete a requirement."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/requirements/?project_id={setup["project_id"]}')

    client.post('/requirements/create', data={
        'title': 'To Be Deleted Requirement',
        'description': 'This will be deleted.',
        'category': 'Functional',
        'priority': 'Could Have',
        'status': 'Draft'
    }, follow_redirects=True)

    with app.app_context():
        req_id = Requirement.query.first().id

    resp = client.post(f'/requirements/{req_id}/delete', follow_redirects=True)
    assert resp.status_code == 200
    with app.app_context():
        assert db.session.get(Requirement, req_id) is None


def test_delete_requirement_non_lead_blocked(client, setup, app):
    """Developer (non-lead) cannot delete a requirement; receives 403."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/requirements/?project_id={setup["project_id"]}')
    client.post('/requirements/create', data={
        'title': 'Protected Requirement',
        'description': 'Developer should not delete this.',
        'category': 'Functional',
        'priority': 'Must Have',
        'status': 'Draft'
    }, follow_redirects=True)

    with app.app_context():
        req_id = Requirement.query.first().id

    # Log out and log in as dev
    client.get('/auth/logout')
    login(client, 'dev@college.edu', 'DevPass123!')
    client.get(f'/requirements/?project_id={setup["project_id"]}')

    resp = client.post(f'/requirements/{req_id}/delete', follow_redirects=False)
    assert resp.status_code == 403


# =============================================================
# 5. AUTHORIZATION TESTS
# =============================================================

def test_unauthenticated_user_redirected_to_login(client, setup):
    """Unauthenticated GET is redirected to login (302)."""
    resp = client.get(f'/requirements/?project_id={setup["project_id"]}')
    assert resp.status_code == 302
    assert '/auth/login' in resp.headers['Location']


def test_outsider_cannot_access_requirements(client, setup):
    """Non-member student is redirected away from project requirements."""
    login(client, 'out@college.edu', 'OutPass123!')
    resp = client.get(f'/requirements/?project_id={setup["project_id"]}')
    # active_project_required: outsider has no project → redirect to /projects/
    assert resp.status_code in [302, 403]


def test_requirements_index_shows_project_reqs(client, setup, app):
    """Index page lists requirements belonging to the active project."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/requirements/?project_id={setup["project_id"]}')
    client.post('/requirements/create', data={
        'title': 'Visible Requirement On List',
        'description': 'This should appear on the index.',
        'category': 'Functional',
        'priority': 'Must Have',
        'status': 'Draft'
    }, follow_redirects=True)

    resp = client.get(f'/requirements/?project_id={setup["project_id"]}')
    assert resp.status_code == 200
    assert b'Visible Requirement On List' in resp.data


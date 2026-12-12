"""
SE ProjectHub - Step 3 Automated Test Suite
-------------------------------------------
Tests:
1. Project Creation (valid inputs, auto-lead assignment, validation failures)
2. Project Portfolio Listing (shows only user's projects)
3. Project Details / Workspace Access (authorized vs unauthorized)
4. Project Editing (owner/lead permitted, regular member blocked with 403)
5. Project Deletion (owner permitted, non-owner blocked with 403, cascading cleanup)
6. Team Member Assignment (by email, role assignment)
7. Unregistered Email Handling
8. Duplicate Membership Prevention
9. Team Member Removal (authorized lead, creator protected from removal)
10. Team Management Authorization (non-lead blocked with 403)
11. Student Search API
"""

import pytest
from app import create_app, db
from app.models import User, Project, ProjectMember
from config import Config

class Step3TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False  # Disabled for unit tests to test business logic directly
    SECRET_KEY = 'step3-test-key-2026'

@pytest.fixture
def app():
    application = create_app(Step3TestConfig)
    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def test_users(app):
    """Seed test users: 3 students, 1 faculty."""
    with app.app_context():
        lead = User(full_name="Lead Student", email="lead@college.edu", role="student")
        lead.set_password("LeadPass123!")

        dev = User(full_name="Dev Student", email="dev@college.edu", role="student")
        dev.set_password("DevPass123!")

        tester = User(full_name="QA Student", email="tester@college.edu", role="student")
        tester.set_password("TesterPass123!")

        other = User(full_name="Unrelated Student", email="other@college.edu", role="student")
        other.set_password("OtherPass123!")

        faculty = User(full_name="Prof. Guide", email="prof@college.edu", role="faculty")
        faculty.set_password("ProfPass123!")

        db.session.add_all([lead, dev, tester, other, faculty])
        db.session.commit()

        return {
            'lead_id': lead.id,
            'dev_id': dev.id,
            'tester_id': tester.id,
            'other_id': other.id,
            'faculty_id': faculty.id
        }


# ============================================================
# 1. PROJECT CREATION TESTS
# ============================================================

def test_create_project_success(client, test_users, app):
    """Verifies that an authenticated student can create a new project with specifications."""
    # Log in as lead
    client.post('/auth/login', data={'email': 'lead@college.edu', 'password': 'LeadPass123!'})

    response = client.post('/projects/create', data={
        'title': 'AI Automated Code Reviewer',
        'domain': 'AI/ML',
        'description': 'Static analysis with LLMs',
        'objectives': 'Demonstrate continuous code inspection and defect classification',
        'repo_url': 'https://github.com/lead/ai-code-reviewer',
        'status': 'Planning',
        'start_date': '2026-01-15',
        'end_date': '2026-05-30'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"AI Automated Code Reviewer" in response.data

    with app.app_context():
        proj = Project.query.filter_by(title='AI Automated Code Reviewer').first()
        assert proj is not None
        assert proj.domain == 'AI/ML'
        assert proj.created_by == test_users['lead_id']
        assert proj.status == 'Planning'
        assert proj.start_date.strftime('%Y-%m-%d') == '2026-01-15'
        assert proj.end_date.strftime('%Y-%m-%d') == '2026-05-30'

        # Verify creator is automatically enrolled as Team Lead in project_members
        membership = proj.members.filter_by(user_id=test_users['lead_id']).first()
        assert membership is not None
        assert membership.project_role == 'Team Lead'


def test_create_project_missing_title_rejected(client, test_users):
    """Verifies project creation fails if title is empty."""
    client.post('/auth/login', data={'email': 'lead@college.edu', 'password': 'LeadPass123!'})

    response = client.post('/projects/create', data={
        'title': '',
        'domain': 'Web Development'
    })
    assert response.status_code == 400
    assert b"Project title is required" in response.data


def test_create_project_invalid_date_sequence_rejected(client, test_users):
    """Verifies that end date before start date is rejected."""
    client.post('/auth/login', data={'email': 'lead@college.edu', 'password': 'LeadPass123!'})

    response = client.post('/projects/create', data={
        'title': 'Timeline Test Project',
        'domain': 'Testing',
        'start_date': '2026-05-01',
        'end_date': '2026-01-01'  # Invalid: end date is before start date
    })
    assert response.status_code == 400
    assert b"cannot be earlier than project start date" in response.data


# ============================================================
# 2. PORTFOLIO & WORKSPACE VIEWING TESTS
# ============================================================

def test_view_projects_list_shows_only_assigned_projects(client, test_users, app):
    """Verifies that the portfolio shows projects the user is involved in, but not unrelated ones."""
    with app.app_context():
        p1 = Project(title="Lead's Project", domain="Web", created_by=test_users['lead_id'])
        p2 = Project(title="Unrelated Project", domain="Cloud", created_by=test_users['other_id'])
        db.session.add_all([p1, p2])
        db.session.commit()

        # Add Lead as member of p1
        db.session.add(ProjectMember(project_id=p1.id, user_id=test_users['lead_id'], project_role='Team Lead'))
        db.session.commit()

    # Log in as Lead
    client.post('/auth/login', data={'email': 'lead@college.edu', 'password': 'LeadPass123!'})
    response = client.get('/projects/')
    assert response.status_code == 200
    assert b"Lead&#39;s Project" in response.data or b"Lead's Project" in response.data
    assert b"Unrelated Project" not in response.data


def test_project_workspace_access_authorized(client, test_users, app):
    """Owner can view the workspace detail page."""
    with app.app_context():
        p = Project(title="Mobile Health Tracker", domain="Mobile", created_by=test_users['lead_id'])
        db.session.add(p)
        db.session.commit()
        pid = p.id

    client.post('/auth/login', data={'email': 'lead@college.edu', 'password': 'LeadPass123!'})
    response = client.get(f'/projects/{pid}')
    assert response.status_code == 200
    assert b"Mobile Health Tracker" in response.data


def test_project_workspace_access_unauthorized_blocked(client, test_users, app):
    """Non-member student is blocked with HTTP 403."""
    with app.app_context():
        p = Project(title="Confidential Capstone", domain="Security", created_by=test_users['lead_id'])
        db.session.add(p)
        db.session.commit()
        pid = p.id

    # Log in as Unrelated Student
    client.post('/auth/login', data={'email': 'other@college.edu', 'password': 'OtherPass123!'})
    response = client.get(f'/projects/{pid}')
    assert response.status_code == 403


# ============================================================
# 3. PROJECT EDITING TESTS
# ============================================================

def test_edit_project_authorized_lead(client, test_users, app):
    """Lead can update project metadata."""
    with app.app_context():
        p = Project(title="Old Title", domain="Old Domain", status="Planning", created_by=test_users['lead_id'])
        db.session.add(p)
        db.session.commit()
        pid = p.id

    client.post('/auth/login', data={'email': 'lead@college.edu', 'password': 'LeadPass123!'})
    response = client.post(f'/projects/{pid}/edit', data={
        'title': 'New Updated Title',
        'domain': 'Updated Domain',
        'status': 'In Progress',
        'description': 'Updated description',
        'objectives': 'Updated objectives'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"New Updated Title" in response.data

    with app.app_context():
        updated = db.session.get(Project, pid)
        assert updated.title == 'New Updated Title'
        assert updated.status == 'In Progress'


def test_edit_project_unauthorized_regular_member_blocked(client, test_users, app):
    """A team member who is only a 'Developer' cannot edit project details."""
    with app.app_context():
        p = Project(title="Lead Project", domain="Web", created_by=test_users['lead_id'])
        db.session.add(p)
        db.session.commit()

        # Add dev as regular Developer
        db.session.add(ProjectMember(project_id=p.id, user_id=test_users['dev_id'], project_role='Developer'))
        db.session.commit()
        pid = p.id

    # Log in as Dev
    client.post('/auth/login', data={'email': 'dev@college.edu', 'password': 'DevPass123!'})
    response = client.post(f'/projects/{pid}/edit', data={
        'title': 'Hacked Title',
        'domain': 'Hacked Domain'
    })
    assert response.status_code == 403


# ============================================================
# 4. PROJECT DELETION TESTS
# ============================================================

def test_delete_project_owner_only(client, test_users, app):
    """Project creator can delete project."""
    with app.app_context():
        p = Project(title="To Be Deleted", domain="Testing", created_by=test_users['lead_id'])
        db.session.add(p)
        db.session.commit()
        pid = p.id

    client.post('/auth/login', data={'email': 'lead@college.edu', 'password': 'LeadPass123!'})
    response = client.post(f'/projects/{pid}/delete', follow_redirects=True)
    assert response.status_code == 200
    assert b"deleted" in response.data

    with app.app_context():
        assert db.session.get(Project, pid) is None


def test_delete_project_non_owner_blocked(client, test_users, app):
    """Team member who did not create the project cannot delete it."""
    with app.app_context():
        p = Project(title="Protected Project", domain="Testing", created_by=test_users['lead_id'])
        db.session.add(p)
        db.session.commit()

        db.session.add(ProjectMember(project_id=p.id, user_id=test_users['dev_id'], project_role='Developer'))
        db.session.commit()
        pid = p.id

    # Log in as Dev
    client.post('/auth/login', data={'email': 'dev@college.edu', 'password': 'DevPass123!'})
    response = client.post(f'/projects/{pid}/delete')
    assert response.status_code == 403

    with app.app_context():
        assert db.session.get(Project, pid) is not None


# ============================================================
# 5. TEAM MEMBER MANAGEMENT TESTS
# ============================================================

def test_add_team_member_success(client, test_users, app):
    """Lead adds registered student by email as Developer."""
    with app.app_context():
        p = Project(title="Team Test Project", domain="Web", created_by=test_users['lead_id'])
        db.session.add(p)
        db.session.commit()
        pid = p.id

    client.post('/auth/login', data={'email': 'lead@college.edu', 'password': 'LeadPass123!'})
    response = client.post(f'/projects/{pid}/team/add', data={
        'email': 'dev@college.edu',
        'project_role': 'Developer'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Added Dev Student (dev@college.edu) as Developer" in response.data

    with app.app_context():
        member = ProjectMember.query.filter_by(project_id=pid, user_id=test_users['dev_id']).first()
        assert member is not None
        assert member.project_role == 'Developer'


def test_add_team_member_unregistered_email(client, test_users, app):
    """Attempting to add unregistered email fails gracefully."""
    with app.app_context():
        p = Project(title="Team Project", domain="Web", created_by=test_users['lead_id'])
        db.session.add(p)
        db.session.commit()
        pid = p.id

    client.post('/auth/login', data={'email': 'lead@college.edu', 'password': 'LeadPass123!'})
    response = client.post(f'/projects/{pid}/team/add', data={
        'email': 'notfound@college.edu',
        'project_role': 'Tester'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"No registered student or faculty found" in response.data


def test_add_duplicate_team_member_prevented(client, test_users, app):
    """Attempting to add an existing member is caught and rejected gracefully."""
    with app.app_context():
        p = Project(title="Duplicate Test", domain="Web", created_by=test_users['lead_id'])
        db.session.add(p)
        db.session.commit()

        db.session.add(ProjectMember(project_id=p.id, user_id=test_users['dev_id'], project_role='Developer'))
        db.session.commit()
        pid = p.id

    client.post('/auth/login', data={'email': 'lead@college.edu', 'password': 'LeadPass123!'})
    response = client.post(f'/projects/{pid}/team/add', data={
        'email': 'dev@college.edu',
        'project_role': 'Tester'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"already an assigned member" in response.data


def test_remove_team_member_authorized(client, test_users, app):
    """Lead can remove an assigned member."""
    with app.app_context():
        p = Project(title="Remove Test", domain="Web", created_by=test_users['lead_id'])
        db.session.add(p)
        db.session.commit()

        mem = ProjectMember(project_id=p.id, user_id=test_users['dev_id'], project_role='Developer')
        db.session.add(mem)
        db.session.commit()
        pid = p.id
        mid = mem.id

    client.post('/auth/login', data={'email': 'lead@college.edu', 'password': 'LeadPass123!'})
    response = client.post(f'/projects/{pid}/team/remove/{mid}', follow_redirects=True)
    assert response.status_code == 200
    assert b"Removed Dev Student from the project team" in response.data

    with app.app_context():
        assert db.session.get(ProjectMember, mid) is None


def test_remove_project_owner_prevented(client, test_users, app):
    """System prevents removing the project owner from the team."""
    with app.app_context():
        p = Project(title="Owner Protect Test", domain="Web", created_by=test_users['lead_id'])
        db.session.add(p)
        db.session.commit()

        lead_mem = ProjectMember(project_id=p.id, user_id=test_users['lead_id'], project_role='Team Lead')
        db.session.add(lead_mem)
        db.session.commit()
        pid = p.id
        mid = lead_mem.id

    client.post('/auth/login', data={'email': 'lead@college.edu', 'password': 'LeadPass123!'})
    response = client.post(f'/projects/{pid}/team/remove/{mid}', follow_redirects=True)
    assert response.status_code == 200
    assert b"creator/owner cannot be removed" in response.data

    with app.app_context():
        assert db.session.get(ProjectMember, mid) is not None


def test_team_management_unauthorized_member_blocked(client, test_users, app):
    """Regular Developer cannot add or remove team members (403)."""
    with app.app_context():
        p = Project(title="Auth Check Project", domain="Web", created_by=test_users['lead_id'])
        db.session.add(p)
        db.session.commit()

        dev_mem = ProjectMember(project_id=p.id, user_id=test_users['dev_id'], project_role='Developer')
        db.session.add(dev_mem)
        db.session.commit()
        pid = p.id

    # Log in as Dev
    client.post('/auth/login', data={'email': 'dev@college.edu', 'password': 'DevPass123!'})

    # Dev tries to add tester
    add_resp = client.post(f'/projects/{pid}/team/add', data={
        'email': 'tester@college.edu',
        'project_role': 'Tester'
    })
    assert add_resp.status_code == 403


def test_search_students_endpoint(client, test_users):
    """Verifies search endpoint returns JSON list of matching users."""
    client.post('/auth/login', data={'email': 'lead@college.edu', 'password': 'LeadPass123!'})

    response = client.get('/projects/search-students?q=dev')
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 1
    assert data[0]['email'] == 'dev@college.edu'
    assert data[0]['full_name'] == 'Dev Student'


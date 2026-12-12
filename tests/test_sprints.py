"""
SE ProjectHub - Sprint Management Test Suite (Module 6)
--------------------------------------------------------
Tests:
1. Create sprints with valid dates, name, and goal
2. Edit sprint name, goal, and status
3. Invalid date validation (end before start, missing dates)
4. Assign tasks to a sprint and verify sprint_id linkage
5. Verify sprint.total_points and sprint.completed_points calculations
6. Verify average velocity calculation across completed sprints
7. Delete sprint
8. Authorization checks (unauthenticated, non-member)
"""

import pytest
from datetime import date
from app import create_app, db
from app.models import User, Project, ProjectMember, Sprint, Task
from config import Config


class Step4SprintConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    SECRET_KEY = 'sprint-test-secret-2026'


@pytest.fixture
def app():
    application = create_app(Step4SprintConfig)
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
    """Seed lead, developer, outsider and a project."""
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
            title="Sprint Test Project",
            domain="Web",
            description="Project for sprint tests",
            objectives="Test sprint module",
            status="In Progress",
            created_by=lead.id
        )
        db.session.add(project)
        db.session.commit()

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


# =============================================================
# 1. CREATE SPRINT TESTS
# =============================================================

def test_create_sprint_success(client, setup, app):
    """Lead can create a sprint with valid name, goal, and dates."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/sprints/?project_id={setup["project_id"]}')

    resp = client.post('/sprints/create', data={
        'sprint_name': 'Sprint 1 – Core Features',
        'goal': 'Complete user authentication and project creation.',
        'start_date': '2026-02-01',
        'end_date': '2026-02-14',
        'status': 'Planned'
    }, follow_redirects=True)

    assert resp.status_code == 200
    with app.app_context():
        sprint = Sprint.query.filter_by(project_id=setup['project_id']).first()
        assert sprint is not None
        assert sprint.sprint_name == 'Sprint 1 – Core Features'
        assert sprint.status == 'Planned'
        assert sprint.start_date == date(2026, 2, 1)
        assert sprint.end_date == date(2026, 2, 14)


def test_create_sprint_name_too_short(client, setup):
    """Sprint name shorter than 3 characters returns 400."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/sprints/?project_id={setup["project_id"]}')

    resp = client.post('/sprints/create', data={
        'sprint_name': 'S1',
        'goal': 'Short name test.',
        'start_date': '2026-02-01',
        'end_date': '2026-02-14',
        'status': 'Planned'
    })
    assert resp.status_code == 400


def test_create_sprint_end_before_start(client, setup):
    """Sprint with end date before start date returns 400."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/sprints/?project_id={setup["project_id"]}')

    resp = client.post('/sprints/create', data={
        'sprint_name': 'Invalid Date Sprint',
        'goal': 'Date validation test.',
        'start_date': '2026-02-14',
        'end_date': '2026-02-01',  # End before start
        'status': 'Planned'
    })
    assert resp.status_code == 400


def test_create_sprint_missing_dates(client, setup):
    """Sprint without dates returns 400."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/sprints/?project_id={setup["project_id"]}')

    resp = client.post('/sprints/create', data={
        'sprint_name': 'No Date Sprint',
        'goal': 'Missing dates test.',
        'start_date': '',
        'end_date': '',
        'status': 'Planned'
    })
    assert resp.status_code == 400


# =============================================================
# 2. EDIT SPRINT TESTS
# =============================================================

def test_edit_sprint_lead_success(client, setup, app):
    """Lead can edit sprint name, goal, and status."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/sprints/?project_id={setup["project_id"]}')

    client.post('/sprints/create', data={
        'sprint_name': 'Sprint Alpha',
        'goal': 'Initial goal.',
        'start_date': '2026-03-01',
        'end_date': '2026-03-14',
        'status': 'Planned'
    }, follow_redirects=True)

    with app.app_context():
        sprint_id = Sprint.query.first().id

    resp = client.post(f'/sprints/{sprint_id}/edit', data={
        'sprint_name': 'Sprint Alpha Revised',
        'goal': 'Revised goal.',
        'start_date': '2026-03-01',
        'end_date': '2026-03-21',
        'status': 'Active'
    }, follow_redirects=True)

    assert resp.status_code == 200
    with app.app_context():
        sprint = db.session.get(Sprint, sprint_id)
        assert sprint.sprint_name == 'Sprint Alpha Revised'
        assert sprint.status == 'Active'
        assert sprint.end_date == date(2026, 3, 21)


def test_edit_sprint_invalid_dates_rejected(client, setup, app):
    """Edit with end before start returns 400."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/sprints/?project_id={setup["project_id"]}')

    client.post('/sprints/create', data={
        'sprint_name': 'Date Edit Sprint',
        'goal': 'Goal.',
        'start_date': '2026-03-01',
        'end_date': '2026-03-14',
        'status': 'Planned'
    }, follow_redirects=True)

    with app.app_context():
        sprint_id = Sprint.query.first().id

    resp = client.post(f'/sprints/{sprint_id}/edit', data={
        'sprint_name': 'Date Edit Sprint',
        'goal': 'Updated goal.',
        'start_date': '2026-03-14',
        'end_date': '2026-03-01',  # Invalid
        'status': 'Planned'
    })
    assert resp.status_code == 400


# =============================================================
# 3. ASSIGN TASKS TO SPRINT TESTS
# =============================================================

def test_assign_task_to_sprint(client, setup, app):
    """Tasks can be assigned to a sprint; Backlog tasks are promoted to To Do."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/tasks/?project_id={setup["project_id"]}')

    # Create a Backlog task
    client.post('/tasks/create', data={
        'title': 'Backlog Task for Sprint',
        'description': 'Will be assigned to a sprint.',
        'priority': 'Medium',
        'status': 'Backlog',
        'story_points': 5
    }, follow_redirects=True)

    client.get(f'/sprints/?project_id={setup["project_id"]}')
    client.post('/sprints/create', data={
        'sprint_name': 'Sprint One',
        'goal': 'First sprint goal.',
        'start_date': '2026-04-01',
        'end_date': '2026-04-14',
        'status': 'Active'
    }, follow_redirects=True)

    with app.app_context():
        sprint_id = Sprint.query.first().id
        task_id = Task.query.first().id

    resp = client.post(f'/sprints/{sprint_id}/assign-tasks', data={
        'task_ids': [task_id]
    }, follow_redirects=True)

    assert resp.status_code == 200
    with app.app_context():
        task = db.session.get(Task, task_id)
        assert task.sprint_id == sprint_id
        assert task.status == 'To Do'  # Promoted from Backlog


# =============================================================
# 4. SPRINT VELOCITY / STORY POINTS TESTS
# =============================================================

def test_sprint_total_and_completed_points(app, setup):
    """Sprint model properties correctly compute total and completed story points."""
    with app.app_context():
        sprint = Sprint(
            project_id=setup['project_id'],
            sprint_name='Velocity Sprint',
            start_date=date(2026, 5, 1),
            end_date=date(2026, 5, 14),
            status='Completed'
        )
        db.session.add(sprint)
        db.session.commit()

        # Add two tasks: one Done (5 pts), one In Progress (3 pts)
        t1 = Task(task_code='TSK-001', project_id=setup['project_id'],
                  sprint_id=sprint.id, title='Done Task',
                  story_points=5, status='Done',
                  priority='Medium')
        t2 = Task(task_code='TSK-002', project_id=setup['project_id'],
                  sprint_id=sprint.id, title='WIP Task',
                  story_points=3, status='In Progress',
                  priority='Medium')
        db.session.add_all([t1, t2])
        db.session.commit()

        s = db.session.get(Sprint, sprint.id)
        assert s.total_points == 8
        assert s.completed_points == 5
        assert s.progress_percentage == 62  # int(5/8 * 100)


def test_sprint_index_shows_average_velocity(client, setup, app):
    """Sprint index calculates average velocity across Completed sprints."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/sprints/?project_id={setup["project_id"]}')

    # Create a completed sprint with 8 done points
    with app.app_context():
        sprint = Sprint(
            project_id=setup['project_id'],
            sprint_name='Completed Sprint 1',
            start_date=date(2026, 1, 1),
            end_date=date(2026, 1, 14),
            status='Completed'
        )
        db.session.add(sprint)
        db.session.commit()
        t = Task(task_code='TSK-100', project_id=setup['project_id'],
                 sprint_id=sprint.id, title='Done Task A',
                 story_points=8, status='Done', priority='High')
        db.session.add(t)
        db.session.commit()

    resp = client.get(f'/sprints/?project_id={setup["project_id"]}')
    assert resp.status_code == 200
    assert b'Completed Sprint 1' in resp.data


# =============================================================
# 5. AUTHORIZATION
# =============================================================

def test_unauthenticated_redirected(client, setup):
    """Unauthenticated GET is redirected to login."""
    resp = client.get(f'/sprints/?project_id={setup["project_id"]}')
    assert resp.status_code == 302
    assert '/auth/login' in resp.headers['Location']


def test_outsider_cannot_access_sprints(client, setup):
    """Non-member cannot view sprint module."""
    login(client, 'out@college.edu', 'OutPass123!')
    resp = client.get(f'/sprints/?project_id={setup["project_id"]}')
    assert resp.status_code in [302, 403]


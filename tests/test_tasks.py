"""
SE ProjectHub - Agile Kanban Task Management Test Suite (Module 5)
-------------------------------------------------------------------
Tests:
1. Create tasks with Fibonacci story points on the Kanban board
2. Assign tasks to project members
3. Move tasks between Kanban stages (Backlog → Done)
4. Validate story points (only Fibonacci values allowed)
5. Validate title length constraints
6. Test unauthorized access by non-members
7. Edit task details
8. Delete tasks (lead only)
"""

import pytest
from app import create_app, db
from app.models import User, Project, ProjectMember, Task
from config import Config


class Step4TaskConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    SECRET_KEY = 'task-test-secret-2026'


@pytest.fixture
def app():
    application = create_app(Step4TaskConfig)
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
    """Create lead, developer, outsider users and a project."""
    with app.app_context():
        lead = User(full_name="Lead Student", email="lead@college.edu", role="student")
        lead.set_password("LeadPass123!")

        dev = User(full_name="Dev Student", email="dev@college.edu", role="student")
        dev.set_password("DevPass123!")

        outsider = User(full_name="Outsider", email="out@college.edu", role="student")
        outsider.set_password("OutPass123!")

        db.session.add_all([lead, dev, outsider])
        db.session.commit()

        project = Project(
            title="Kanban Test Project",
            domain="Web",
            description="Project for Kanban task tests",
            objectives="Test Kanban module",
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
# 1. CREATE TASK TESTS
# =============================================================

def test_create_task_success(client, setup, app):
    """Lead creates a task; auto-code TSK-001 assigned, story points saved."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/tasks/?project_id={setup["project_id"]}')

    resp = client.post('/tasks/create', data={
        'title': 'Implement User Authentication',
        'description': 'Build login and registration screens.',
        'priority': 'High',
        'status': 'To Do',
        'story_points': 5,
    }, follow_redirects=True)

    assert resp.status_code == 200
    with app.app_context():
        task = Task.query.filter_by(project_id=setup['project_id']).first()
        assert task is not None
        assert task.task_code == 'TSK-001'
        assert task.story_points == 5
        assert task.status == 'To Do'


def test_create_multiple_tasks_sequential_codes(client, setup, app):
    """Creating three tasks generates TSK-001, TSK-002, TSK-003."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/tasks/?project_id={setup["project_id"]}')

    for i in range(3):
        client.post('/tasks/create', data={
            'title': f'Task Number {i+1}',
            'description': 'Task description.',
            'priority': 'Medium',
            'status': 'Backlog',
            'story_points': 3
        }, follow_redirects=True)

    with app.app_context():
        tasks = Task.query.filter_by(project_id=setup['project_id']).order_by(Task.id).all()
        codes = [t.task_code for t in tasks]
        assert codes == ['TSK-001', 'TSK-002', 'TSK-003']


def test_create_task_with_assignee(client, setup, app):
    """Task can be assigned to a project member."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/tasks/?project_id={setup["project_id"]}')

    resp = client.post('/tasks/create', data={
        'title': 'Assigned Task',
        'description': 'This task has an assignee.',
        'priority': 'Medium',
        'status': 'To Do',
        'story_points': 2,
        'assigned_to': setup['dev_id']
    }, follow_redirects=True)

    assert resp.status_code == 200
    with app.app_context():
        task = Task.query.filter_by(project_id=setup['project_id']).first()
        assert task.assigned_to == setup['dev_id']


def test_all_fibonacci_story_points_accepted(client, setup, app):
    """All valid Fibonacci story point values (1,2,3,5,8,13) are saved correctly."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/tasks/?project_id={setup["project_id"]}')

    fibonacci = [1, 2, 3, 5, 8, 13]
    for pts in fibonacci:
        client.post('/tasks/create', data={
            'title': f'Task with {pts} story points',
            'description': 'Fibonacci point task.',
            'priority': 'Low',
            'status': 'Backlog',
            'story_points': pts
        }, follow_redirects=True)

    with app.app_context():
        tasks = Task.query.filter_by(project_id=setup['project_id']).order_by(Task.id).all()
        saved_points = [t.story_points for t in tasks]
        assert saved_points == fibonacci


# =============================================================
# 2. VALIDATION TESTS
# =============================================================

def test_create_task_title_too_short(client, setup):
    """Title shorter than 3 characters returns 400."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/tasks/?project_id={setup["project_id"]}')

    resp = client.post('/tasks/create', data={
        'title': 'AB',
        'description': 'Valid description.',
        'priority': 'Medium',
        'status': 'Backlog',
        'story_points': 3
    })
    assert resp.status_code == 400


def test_invalid_story_points_default_to_one(client, setup, app):
    """Non-Fibonacci story points default to 1."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/tasks/?project_id={setup["project_id"]}')

    client.post('/tasks/create', data={
        'title': 'Task with invalid points',
        'description': 'Non-Fibonacci story points should default to 1.',
        'priority': 'Medium',
        'status': 'Backlog',
        'story_points': 7  # Not a valid Fibonacci point
    }, follow_redirects=True)

    with app.app_context():
        task = Task.query.filter_by(project_id=setup['project_id']).first()
        assert task.story_points == 1  # Default when invalid


# =============================================================
# 3. KANBAN STAGE MOVE TESTS
# =============================================================

def test_move_task_to_in_progress(client, setup, app):
    """Task can be moved from Backlog to In Progress."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/tasks/?project_id={setup["project_id"]}')

    client.post('/tasks/create', data={
        'title': 'Moveable Task',
        'description': 'Task to be moved on Kanban.',
        'priority': 'Medium',
        'status': 'Backlog',
        'story_points': 3
    }, follow_redirects=True)

    with app.app_context():
        task_id = Task.query.first().id

    resp = client.post(f'/tasks/{task_id}/move', data={
        'status': 'In Progress'
    }, follow_redirects=True)

    assert resp.status_code == 200
    with app.app_context():
        task = db.session.get(Task, task_id)
        assert task.status == 'In Progress'


def test_move_task_to_done(client, setup, app):
    """Task can be moved to Done stage."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/tasks/?project_id={setup["project_id"]}')

    client.post('/tasks/create', data={
        'title': 'Task to Complete',
        'description': 'Will be moved to Done.',
        'priority': 'High',
        'status': 'In Review',
        'story_points': 5
    }, follow_redirects=True)

    with app.app_context():
        task_id = Task.query.first().id

    resp = client.post(f'/tasks/{task_id}/move', data={'status': 'Done'}, follow_redirects=True)
    assert resp.status_code == 200

    with app.app_context():
        task = db.session.get(Task, task_id)
        assert task.status == 'Done'


def test_invalid_stage_name_rejected(client, setup, app):
    """Moving to an invalid stage name does not change the task."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/tasks/?project_id={setup["project_id"]}')

    client.post('/tasks/create', data={
        'title': 'Stage Test Task',
        'description': 'Testing invalid stage rejection.',
        'priority': 'Low',
        'status': 'Backlog',
        'story_points': 1
    }, follow_redirects=True)

    with app.app_context():
        task_id = Task.query.first().id

    client.post(f'/tasks/{task_id}/move', data={'status': 'InvalidStage'}, follow_redirects=True)

    with app.app_context():
        task = db.session.get(Task, task_id)
        assert task.status == 'Backlog'  # Unchanged


# =============================================================
# 4. KANBAN INDEX / AUTHORIZATION
# =============================================================

def test_kanban_board_loads_for_member(client, setup):
    """Developer (project member) can access the Kanban board."""
    login(client, 'dev@college.edu', 'DevPass123!')
    resp = client.get(f'/tasks/?project_id={setup["project_id"]}')
    assert resp.status_code == 200


def test_outsider_cannot_access_kanban(client, setup):
    """Non-member student cannot access the project Kanban board."""
    login(client, 'out@college.edu', 'OutPass123!')
    resp = client.get(f'/tasks/?project_id={setup["project_id"]}')
    assert resp.status_code in [302, 403]


def test_unauthenticated_redirected_to_login(client, setup):
    """Unauthenticated access to Kanban redirects to login."""
    resp = client.get(f'/tasks/?project_id={setup["project_id"]}')
    assert resp.status_code == 302
    assert '/auth/login' in resp.headers['Location']


# =============================================================
# 5. EDIT TASK TEST
# =============================================================

def test_edit_task_lead_success(client, setup, app):
    """Lead can edit task title, priority and story points."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/tasks/?project_id={setup["project_id"]}')

    client.post('/tasks/create', data={
        'title': 'Original Task Title',
        'description': 'Original description.',
        'priority': 'Low',
        'status': 'Backlog',
        'story_points': 1
    }, follow_redirects=True)

    with app.app_context():
        task_id = Task.query.first().id

    resp = client.post(f'/tasks/{task_id}/edit', data={
        'title': 'Updated Task Title',
        'description': 'Updated description.',
        'priority': 'High',
        'status': 'To Do',
        'story_points': 8
    }, follow_redirects=True)

    assert resp.status_code == 200
    with app.app_context():
        task = db.session.get(Task, task_id)
        assert task.title == 'Updated Task Title'
        assert task.priority == 'High'
        assert task.story_points == 8


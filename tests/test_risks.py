"""
SE ProjectHub - Risk Management Test Suite (Module 7)
------------------------------------------------------
Tests:
1. Create risks with auto-generated RSK-XXX codes
2. Verify risk_score = probability x impact
3. Verify risk level classification (Low/Medium/High/Critical)
4. All four risk categories accepted (Technical, Schedule, Resource, Operational)
5. Validation: title too short, missing description or mitigation
6. Edit risk attributes and verify updated score
7. Delete risks (lead only; developer blocked)
8. Authorization: unauthenticated and non-member
"""

import pytest
from app import create_app, db
from app.models import User, Project, ProjectMember, Risk
from config import Config


class Step4RiskConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    SECRET_KEY = 'risk-test-secret-2026'


@pytest.fixture
def app():
    application = create_app(Step4RiskConfig)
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
            title="Risk Test Project",
            domain="Web",
            description="Project for risk tests",
            objectives="Test risk module",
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


def create_risk(client, project_id, title='Test Risk',
                probability=3, impact=3, category='Technical'):
    client.get(f'/risks/?project_id={project_id}')
    return client.post('/risks/create', data={
        'title': title,
        'description': 'Detailed risk description.',
        'category': category,
        'probability': probability,
        'impact': impact,
        'mitigation': 'Apply standard mitigation strategy.',
        'contingency': 'Fallback plan.',
        'status': 'Identified'
    }, follow_redirects=True)


# =============================================================
# 1. CREATE RISK TESTS
# =============================================================

def test_create_risk_success(client, setup, app):
    """Lead creates a risk; RSK-001 code assigned, score computed correctly."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    resp = create_risk(client, setup['project_id'], title='Server Downtime Risk',
                       probability=4, impact=5)

    assert resp.status_code == 200
    with app.app_context():
        risk = Risk.query.filter_by(project_id=setup['project_id']).first()
        assert risk is not None
        assert risk.risk_code == 'RSK-001'
        assert risk.probability == 4
        assert risk.impact == 5
        assert risk.risk_score == 20  # 4 x 5


def test_risk_score_calculation(client, setup, app):
    """Risk score is always probability × impact."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    test_cases = [(1, 1, 1), (2, 3, 6), (5, 5, 25), (3, 4, 12)]
    for prob, imp, expected_score in test_cases:
        create_risk(client, setup['project_id'],
                    title=f'Risk P={prob} I={imp}',
                    probability=prob, impact=imp)

    with app.app_context():
        risks = Risk.query.filter_by(project_id=setup['project_id']).order_by(Risk.id).all()
        for i, (prob, imp, expected_score) in enumerate(test_cases):
            assert risks[i].risk_score == expected_score


def test_risk_level_low(app, setup):
    """Score ≤ 6 → Low level."""
    with app.app_context():
        risk = Risk(risk_code='RSK-T1', project_id=setup['project_id'],
                    title='Low Risk', description='Desc', category='Technical',
                    probability=2, impact=3, risk_score=6,
                    mitigation='Plan', status='Identified')
        db.session.add(risk)
        db.session.commit()
        r = db.session.get(Risk, risk.id)
        assert r.level == 'Low'


def test_risk_level_medium(app, setup):
    """Score 7–12 → Medium level."""
    with app.app_context():
        risk = Risk(risk_code='RSK-T2', project_id=setup['project_id'],
                    title='Medium Risk', description='Desc', category='Schedule',
                    probability=3, impact=3, risk_score=9,
                    mitigation='Plan', status='Identified')
        db.session.add(risk)
        db.session.commit()
        r = db.session.get(Risk, risk.id)
        assert r.level == 'Medium'


def test_risk_level_high(app, setup):
    """Score 13–19 → High level."""
    with app.app_context():
        risk = Risk(risk_code='RSK-T3', project_id=setup['project_id'],
                    title='High Risk', description='Desc', category='Resource',
                    probability=4, impact=4, risk_score=16,
                    mitigation='Plan', status='Open')
        db.session.add(risk)
        db.session.commit()
        r = db.session.get(Risk, risk.id)
        assert r.level == 'High'


def test_risk_level_critical(app, setup):
    """Score ≥ 20 → Critical level."""
    with app.app_context():
        risk = Risk(risk_code='RSK-T4', project_id=setup['project_id'],
                    title='Critical Risk', description='Desc', category='Operational',
                    probability=5, impact=5, risk_score=25,
                    mitigation='Plan', status='Open')
        db.session.add(risk)
        db.session.commit()
        r = db.session.get(Risk, risk.id)
        assert r.level == 'Critical'


def test_all_risk_categories_accepted(client, setup, app):
    """All four categories (Technical, Schedule, Resource, Operational) are saved."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    categories = ['Technical', 'Schedule', 'Resource', 'Operational']
    for cat in categories:
        create_risk(client, setup['project_id'],
                    title=f'{cat} Category Risk', category=cat)

    with app.app_context():
        risks = Risk.query.filter_by(project_id=setup['project_id']).all()
        saved_cats = [r.category for r in risks]
        for cat in categories:
            assert cat in saved_cats


def test_sequential_risk_codes(client, setup, app):
    """Creating three risks generates RSK-001, RSK-002, RSK-003."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    for i in range(3):
        create_risk(client, setup['project_id'], title=f'Risk Number {i+1}')

    with app.app_context():
        risks = Risk.query.filter_by(project_id=setup['project_id']).order_by(Risk.id).all()
        codes = [r.risk_code for r in risks]
        assert codes == ['RSK-001', 'RSK-002', 'RSK-003']


# =============================================================
# 2. VALIDATION TESTS
# =============================================================

def test_create_risk_title_too_short(client, setup):
    """Title shorter than 3 characters returns 400."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/risks/?project_id={setup["project_id"]}')

    resp = client.post('/risks/create', data={
        'title': 'XY',
        'description': 'Valid description.',
        'category': 'Technical',
        'probability': 3,
        'impact': 3,
        'mitigation': 'Valid mitigation plan.',
        'status': 'Identified'
    })
    assert resp.status_code == 400


def test_create_risk_missing_mitigation(client, setup):
    """Missing mitigation plan returns 400."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/risks/?project_id={setup["project_id"]}')

    resp = client.post('/risks/create', data={
        'title': 'Risk Without Mitigation',
        'description': 'Has no mitigation.',
        'category': 'Technical',
        'probability': 3,
        'impact': 3,
        'mitigation': '',  # Missing
        'status': 'Identified'
    })
    assert resp.status_code == 400


# =============================================================
# 3. EDIT RISK TESTS
# =============================================================

def test_edit_risk_lead_success(client, setup, app):
    """Lead can update risk probability, impact, and score is recalculated."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    create_risk(client, setup['project_id'], title='Original Risk', probability=2, impact=2)

    with app.app_context():
        risk_id = Risk.query.first().id

    client.get(f'/risks/?project_id={setup["project_id"]}')
    resp = client.post(f'/risks/{risk_id}/edit', data={
        'title': 'Updated Risk Title',
        'description': 'Updated description.',
        'category': 'Schedule',
        'probability': 5,
        'impact': 4,
        'mitigation': 'Updated mitigation strategy.',
        'status': 'Open'
    }, follow_redirects=True)

    assert resp.status_code == 200
    with app.app_context():
        risk = db.session.get(Risk, risk_id)
        assert risk.title == 'Updated Risk Title'
        assert risk.probability == 5
        assert risk.impact == 4
        assert risk.risk_score == 20
        assert risk.status == 'Open'


# =============================================================
# 4. DELETE RISK TESTS
# =============================================================

def test_delete_risk_lead_success(client, setup, app):
    """Lead can delete a risk."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    create_risk(client, setup['project_id'], title='Risk to Delete')

    with app.app_context():
        risk_id = Risk.query.first().id

    client.get(f'/risks/?project_id={setup["project_id"]}')
    resp = client.post(f'/risks/{risk_id}/delete', follow_redirects=True)
    assert resp.status_code == 200

    with app.app_context():
        assert db.session.get(Risk, risk_id) is None


def test_delete_risk_developer_blocked(client, setup, app):
    """Developer (non-lead) cannot delete a risk; receives 403."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    create_risk(client, setup['project_id'], title='Protected Risk')

    with app.app_context():
        risk_id = Risk.query.first().id

    client.get('/auth/logout')
    login(client, 'dev@college.edu', 'DevPass123!')
    client.get(f'/risks/?project_id={setup["project_id"]}')

    resp = client.post(f'/risks/{risk_id}/delete', follow_redirects=False)
    assert resp.status_code == 403


# =============================================================
# 5. AUTHORIZATION
# =============================================================

def test_unauthenticated_redirected(client, setup):
    """Unauthenticated GET redirects to login."""
    resp = client.get(f'/risks/?project_id={setup["project_id"]}')
    assert resp.status_code == 302
    assert '/auth/login' in resp.headers['Location']


def test_outsider_cannot_access_risks(client, setup):
    """Non-member cannot access risk module."""
    login(client, 'out@college.edu', 'OutPass123!')
    resp = client.get(f'/risks/?project_id={setup["project_id"]}')
    assert resp.status_code in [302, 403]


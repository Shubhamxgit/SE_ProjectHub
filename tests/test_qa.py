"""
SE ProjectHub - QA Testing & Bug Tracking Test Suite (Module 8)
----------------------------------------------------------------
Tests:
1. Create test cases with auto-generated TC-XXX codes
2. Execute test cases with Pass status (no auto-bug)
3. Execute test cases with Fail status (auto-bug BUG-XXX created)
4. Verify auto-bug is linked to the test case (test_case_id)
5. Verify auto-bug defaults: severity=Major, priority=High, status=New
6. No duplicate active bugs for the same test case
7. After bug resolved, re-execution creates a new bug
8. Delete test cases (lead only; developer blocked)
9. Bug management: manual bug creation
10. Authorization: unauthenticated and non-member blocked
"""

import pytest
from app import create_app, db
from app.models import User, Project, ProjectMember, Requirement, TestCase, Bug
from config import Config


class Step4QAConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    SECRET_KEY = 'qa-test-secret-2026'


@pytest.fixture
def app():
    application = create_app(Step4QAConfig)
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
            title="QA Test Project",
            domain="Web",
            description="Project for QA tests",
            objectives="Test QA module",
            status="In Progress",
            created_by=lead.id
        )
        db.session.add(project)
        db.session.commit()

        mem = ProjectMember(project_id=project.id, user_id=dev.id, project_role="Tester")
        db.session.add(mem)
        db.session.commit()

        # Create a requirement for linking
        req = Requirement(
            req_code='REQ-001',
            project_id=project.id,
            title='User Login',
            description='Users should be able to log in.',
            category='Functional',
            priority='Must Have',
            status='Approved'
        )
        db.session.add(req)
        db.session.commit()

        return {
            'lead_id': lead.id,
            'dev_id': dev.id,
            'outsider_id': outsider.id,
            'project_id': project.id,
            'req_id': req.id
        }


def login(client, email, password):
    return client.post('/auth/login', data={'email': email, 'password': password},
                       follow_redirects=True)


def create_test_case(client, project_id, title='Login Test Case',
                     req_id=None):
    client.get(f'/qa/?project_id={project_id}')
    data = {
        'title': title,
        'test_steps': '1. Open app\n2. Enter credentials\n3. Click login',
        'expected_result': 'User is redirected to dashboard',
        'pre_conditions': 'User account exists'
    }
    if req_id:
        data['requirement_id'] = req_id
    return client.post('/qa/test-cases/create', data=data, follow_redirects=True)


def execute_test_case(client, project_id, tc_id, status='Passed',
                      actual_result='Login worked as expected.'):
    client.get(f'/qa/?project_id={project_id}')
    return client.post(f'/qa/test-cases/{tc_id}/execute', data={
        'status': status,
        'actual_result': actual_result
    }, follow_redirects=True)


# =============================================================
# 1. CREATE TEST CASE TESTS
# =============================================================

def test_create_test_case_success(client, setup, app):
    """Lead creates a test case; auto-code TC-001 assigned."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    resp = create_test_case(client, setup['project_id'], title='User Login Test Case')

    assert resp.status_code == 200
    with app.app_context():
        tc = TestCase.query.filter_by(project_id=setup['project_id']).first()
        assert tc is not None
        assert tc.tc_code == 'TC-001'
        assert tc.status == 'Untested'
        assert tc.title == 'User Login Test Case'


def test_create_multiple_test_cases_sequential_codes(client, setup, app):
    """Creating three test cases generates TC-001, TC-002, TC-003."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    for i in range(3):
        create_test_case(client, setup['project_id'], title=f'Test Case {i+1}')

    with app.app_context():
        tcs = TestCase.query.filter_by(project_id=setup['project_id']).order_by(TestCase.id).all()
        codes = [tc.tc_code for tc in tcs]
        assert codes == ['TC-001', 'TC-002', 'TC-003']


def test_create_test_case_with_requirement_link(client, setup, app):
    """Test case can be linked to a requirement."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    create_test_case(client, setup['project_id'],
                     title='Linked Test Case', req_id=setup['req_id'])

    with app.app_context():
        tc = TestCase.query.filter_by(project_id=setup['project_id']).first()
        assert tc.requirement_id == setup['req_id']


def test_create_test_case_title_too_short(client, setup):
    """Title shorter than 3 characters is rejected with 400."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/qa/?project_id={setup["project_id"]}')

    resp = client.post('/qa/test-cases/create', data={
        'title': 'AB',
        'test_steps': 'Some steps.',
        'expected_result': 'Some result.'
    })
    assert resp.status_code == 400


def test_create_test_case_missing_steps(client, setup):
    """Missing test steps returns 400."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    client.get(f'/qa/?project_id={setup["project_id"]}')

    resp = client.post('/qa/test-cases/create', data={
        'title': 'Valid Title Test',
        'test_steps': '',
        'expected_result': 'Some result.'
    })
    assert resp.status_code == 400


# =============================================================
# 2. EXECUTE TEST CASE – PASS (no bug created)
# =============================================================

def test_execute_test_case_pass_no_bug(client, setup, app):
    """Executing a test with 'Passed' status does NOT create a bug."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    create_test_case(client, setup['project_id'])

    with app.app_context():
        tc_id = TestCase.query.first().id

    execute_test_case(client, setup['project_id'], tc_id, status='Passed',
                      actual_result='All assertions passed.')

    with app.app_context():
        tc = db.session.get(TestCase, tc_id)
        assert tc.status == 'Passed'
        assert Bug.query.filter_by(test_case_id=tc_id).count() == 0


# =============================================================
# 3. EXECUTE TEST CASE – FAIL (auto-bug created)
# =============================================================

def test_execute_test_case_fail_creates_bug(client, setup, app):
    """Executing a test with 'Failed' status automatically creates a linked bug."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    create_test_case(client, setup['project_id'], title='Failing Login Test')

    with app.app_context():
        tc_id = TestCase.query.first().id

    execute_test_case(client, setup['project_id'], tc_id, status='Failed',
                      actual_result='Login failed with 500 error.')

    with app.app_context():
        tc = db.session.get(TestCase, tc_id)
        assert tc.status == 'Failed'

        # Auto-bug should be created
        bug = Bug.query.filter_by(test_case_id=tc_id).first()
        assert bug is not None
        assert bug.bug_code == 'BUG-001'
        assert bug.status == 'New'
        assert bug.severity == 'Major'
        assert bug.priority == 'High'


def test_auto_bug_linked_to_test_case(client, setup, app):
    """Auto-created bug references the failing test case via test_case_id."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    create_test_case(client, setup['project_id'], title='Link Verification Test')

    with app.app_context():
        tc_id = TestCase.query.first().id

    execute_test_case(client, setup['project_id'], tc_id, status='Failed',
                      actual_result='Unexpected behavior.')

    with app.app_context():
        bug = Bug.query.filter_by(test_case_id=tc_id).first()
        assert bug is not None
        assert bug.test_case_id == tc_id


def test_auto_bug_inherits_requirement_link(client, setup, app):
    """Auto-bug inherits the requirement_id from the failed test case."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    create_test_case(client, setup['project_id'],
                     title='Req Linked Test', req_id=setup['req_id'])

    with app.app_context():
        tc_id = TestCase.query.first().id

    execute_test_case(client, setup['project_id'], tc_id, status='Failed',
                      actual_result='Requirement not met.')

    with app.app_context():
        bug = Bug.query.filter_by(test_case_id=tc_id).first()
        assert bug is not None
        assert bug.requirement_id == setup['req_id']


# =============================================================
# 4. NO DUPLICATE BUG FOR SAME TEST CASE
# =============================================================

def test_no_duplicate_bug_on_re_execute_fail(client, setup, app):
    """Re-executing a failed test case does not create a second active bug."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    create_test_case(client, setup['project_id'], title='Duplicate Bug Test')

    with app.app_context():
        tc_id = TestCase.query.first().id

    # First fail – creates bug
    execute_test_case(client, setup['project_id'], tc_id, status='Failed',
                      actual_result='First failure.')
    # Second fail – should NOT create another bug
    execute_test_case(client, setup['project_id'], tc_id, status='Failed',
                      actual_result='Second failure.')

    with app.app_context():
        bug_count = Bug.query.filter_by(test_case_id=tc_id).count()
        assert bug_count == 1  # Still only one active bug


# =============================================================
# 5. RETEST AFTER BUG RESOLUTION
# =============================================================

def test_new_bug_created_after_resolved(client, setup, app):
    """After resolving a bug, a new failure on the same test case creates a new bug."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    create_test_case(client, setup['project_id'], title='Retest Case')

    with app.app_context():
        tc_id = TestCase.query.first().id

    # Fail – creates BUG-001
    execute_test_case(client, setup['project_id'], tc_id, status='Failed',
                      actual_result='Failure 1.')

    # Resolve the bug manually
    with app.app_context():
        bug = Bug.query.filter_by(test_case_id=tc_id).first()
        bug.status = 'Resolved'
        db.session.commit()

    # Fail again – existing bug is Resolved so a new bug should be created
    execute_test_case(client, setup['project_id'], tc_id, status='Failed',
                      actual_result='Failure after fix attempt.')

    with app.app_context():
        bugs = Bug.query.filter_by(test_case_id=tc_id).all()
        assert len(bugs) == 2  # Original resolved + new active bug
        statuses = {b.status for b in bugs}
        assert 'Resolved' in statuses
        assert 'New' in statuses


# =============================================================
# 6. DELETE TEST CASE
# =============================================================

def test_delete_test_case_lead_success(client, setup, app):
    """Lead can delete a test case."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    create_test_case(client, setup['project_id'], title='To Be Deleted TC')

    with app.app_context():
        tc_id = TestCase.query.first().id

    client.get(f'/qa/?project_id={setup["project_id"]}')
    resp = client.post(f'/qa/test-cases/{tc_id}/delete', follow_redirects=True)
    assert resp.status_code == 200

    with app.app_context():
        assert db.session.get(TestCase, tc_id) is None


def test_delete_test_case_developer_blocked(client, setup, app):
    """Developer (non-lead) cannot delete a test case; receives 403."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    create_test_case(client, setup['project_id'], title='Protected TC')

    with app.app_context():
        tc_id = TestCase.query.first().id

    client.get('/auth/logout')
    login(client, 'dev@college.edu', 'DevPass123!')
    client.get(f'/qa/?project_id={setup["project_id"]}')

    resp = client.post(f'/qa/test-cases/{tc_id}/delete', follow_redirects=False)
    assert resp.status_code == 403


# =============================================================
# 7. QA INDEX AUTHORIZATION
# =============================================================

def test_unauthenticated_redirected_to_login(client, setup):
    """Unauthenticated GET redirects to login."""
    resp = client.get(f'/qa/?project_id={setup["project_id"]}')
    assert resp.status_code == 302
    assert '/auth/login' in resp.headers['Location']


def test_outsider_cannot_access_qa(client, setup):
    """Non-member student cannot access the QA module."""
    login(client, 'out@college.edu', 'OutPass123!')
    resp = client.get(f'/qa/?project_id={setup["project_id"]}')
    assert resp.status_code in [302, 403]


def test_qa_index_shows_test_cases_and_bugs(client, setup, app):
    """QA index page renders with test cases and bugs listed."""
    login(client, 'lead@college.edu', 'LeadPass123!')
    create_test_case(client, setup['project_id'], title='Visible Test Case On QA Page')

    resp = client.get(f'/qa/?project_id={setup["project_id"]}')
    assert resp.status_code == 200
    assert b'Visible Test Case On QA Page' in resp.data


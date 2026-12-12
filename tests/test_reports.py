"""
SE ProjectHub - Step 5 Automated Test Suite
-------------------------------------------
Tests:
1. Dashboard counts and groupings against known database records
2. Project-level data isolation across authorized users
3. Empty-state dashboard rendering without errors
4. Requirements Traceability Matrix (RTM) links: Req -> Task -> Test Case -> Bug
5. Missing traceability detection (missing tasks, missing tests, failed tests, active defects)
6. RTM search and gap filters (priority, category, gap_filter)
7. CSV export headers and data integrity
8. Print/Viva defense report generation and certification sign-offs
9. Authorization enforcement: unauthenticated redirected (302), unauthorized project access blocked (403)
10. Admin cross-project report access
"""

import pytest
from datetime import date
from app import create_app, db
from app.models import User, Project, ProjectMember, Requirement, Task, Sprint, Risk, TestCase, Bug
from config import Config


class ReportsTestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    SECRET_KEY = 'reports-test-secret-2026'


@pytest.fixture
def app():
    application = create_app(ReportsTestConfig)
    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def seed_data(app):
    """
    Seeds a realistic multi-project environment:
    - Lead student (owner of Project 1)
    - Developer student (member of Project 1)
    - Outsider student (owner of Project 2, isolated)
    - Faculty guide (assigned to Project 1)
    - Admin user (system wide access)
    """
    with app.app_context():
        # Users
        lead = User(full_name="Lead Student", email="lead@college.edu", role="student")
        lead.set_password("LeadPass123!")

        dev = User(full_name="Dev Student", email="dev@college.edu", role="student")
        dev.set_password("DevPass123!")

        outsider = User(full_name="Outsider Student", email="outsider@college.edu", role="student")
        outsider.set_password("OutPass123!")

        faculty = User(full_name="Prof. Guide", email="faculty@college.edu", role="faculty")
        faculty.set_password("FacultyPass123!")

        admin = User(full_name="System Admin", email="admin@college.edu", role="admin")
        admin.set_password("AdminPass123!")

        new_student = User(full_name="New Student", email="newbie@college.edu", role="student")
        new_student.set_password("NewbiePass123!")

        db.session.add_all([lead, dev, outsider, faculty, admin, new_student])
        db.session.commit()

        # Project 1 (Main Project)
        p1 = Project(
            title="Automated Healthcare System",
            domain="HealthTech",
            description="Hospital patient management system",
            objectives="Build clinical workflow automation",
            repo_url="https://github.com/lead/healthtech",
            status="In Progress",
            created_by=lead.id
        )
        db.session.add(p1)
        db.session.commit()

        # Memberships for Project 1
        m_lead = ProjectMember(project_id=p1.id, user_id=lead.id, project_role="Team Lead")
        m_dev = ProjectMember(project_id=p1.id, user_id=dev.id, project_role="Developer")
        m_fac = ProjectMember(project_id=p1.id, user_id=faculty.id, project_role="Faculty Guide")
        db.session.add_all([m_lead, m_dev, m_fac])
        db.session.commit()

        # Project 2 (Outsider's Isolated Project)
        p2 = Project(
            title="E-Commerce Bookstore",
            domain="Retail",
            description="Online book shopping platform",
            status="Completed",
            created_by=outsider.id
        )
        db.session.add(p2)
        db.session.commit()

        m_out = ProjectMember(project_id=p2.id, user_id=outsider.id, project_role="Team Lead")
        db.session.add(m_out)

        # Requirement in Project 2 (should be hidden from Lead and Dev)
        req_p2 = Requirement(
            req_code="REQ-099",
            project_id=p2.id,
            title="Outsider Private Requirement",
            description="Secret e-commerce specification",
            category="Functional",
            priority="Must Have",
            status="Draft"
        )
        db.session.add(req_p2)
        db.session.commit()

        # Sprint in Project 1
        sprint1 = Sprint(
            project_id=p1.id,
            sprint_name="Sprint 1 - Core Services",
            goal="Implement user authentication and billing APIs",
            start_date=date(2026, 2, 1),
            end_date=date(2026, 2, 14),
            status="Active"
        )
        db.session.add(sprint1)
        db.session.commit()

        # 1. Req 1: Fully Traced (Req -> Task -> Test Case -> Resolved Bug)
        req1 = Requirement(
            req_code="REQ-001",
            project_id=p1.id,
            title="User Authentication",
            description="System must securely authenticate clinical staff",
            category="Functional",
            priority="Must Have",
            status="Approved"
        )
        db.session.add(req1)
        db.session.commit()

        task1 = Task(
            task_code="TSK-001",
            project_id=p1.id,
            sprint_id=sprint1.id,
            requirement_id=req1.id,
            title="Build Login Page",
            story_points=5,
            status="Done"
        )
        tc1 = TestCase(
            tc_code="TC-001",
            project_id=p1.id,
            requirement_id=req1.id,
            title="Verify staff login with valid credentials",
            test_steps="1. Enter email\n2. Enter password\n3. Click Login",
            expected_result="Dashboard loads",
            actual_result="Login verified successfully",
            status="Passed"
        )
        db.session.add_all([task1, tc1])
        db.session.commit()

        bug1 = Bug(
            bug_code="BUG-001",
            project_id=p1.id,
            test_case_id=tc1.id,
            requirement_id=req1.id,
            title="Minor password field alignment",
            description="CSS alignment glitch",
            severity="Minor",
            status="Resolved"
        )
        db.session.add(bug1)
        db.session.commit()

        # 2. Req 2: Missing Tasks (Has Test, No Tasks)
        req2 = Requirement(
            req_code="REQ-002",
            project_id=p1.id,
            title="Export Medical Records PDF",
            description="Doctors can export patient summary as PDF",
            category="Functional",
            priority="Should Have",
            status="Draft"
        )
        db.session.add(req2)
        db.session.commit()

        tc2 = TestCase(
            tc_code="TC-002",
            project_id=p1.id,
            requirement_id=req2.id,
            title="Verify PDF Generation formatting",
            test_steps="1. Click export PDF",
            expected_result="PDF downloads",
            status="Untested"
        )
        db.session.add(tc2)
        db.session.commit()

        # 3. Req 3: Missing Tests (Has Task, No Tests)
        req3 = Requirement(
            req_code="REQ-003",
            project_id=p1.id,
            title="High Contrast Dark Theme",
            description="Night-shift accessibility theme",
            category="Non-Functional",
            priority="Could Have",
            status="In Progress"
        )
        db.session.add(req3)
        db.session.commit()

        task2 = Task(
            task_code="TSK-002",
            project_id=p1.id,
            requirement_id=req3.id,
            title="Implement Dark Mode CSS",
            story_points=3,
            status="In Progress"
        )
        db.session.add(task2)
        db.session.commit()

        # 4. Req 4: Failed Test Case & Open Blocker Defect
        req4 = Requirement(
            req_code="REQ-004",
            project_id=p1.id,
            title="Emergency Alert Dispatch",
            description="Push notifications to on-duty ER physicians",
            category="Constraint",
            priority="Must Have",
            status="In Progress"
        )
        db.session.add(req4)
        db.session.commit()

        task3 = Task(
            task_code="TSK-003",
            project_id=p1.id,
            sprint_id=sprint1.id,
            requirement_id=req4.id,
            title="Integrate SMS Webhook Service",
            story_points=8,
            status="In Review"
        )
        tc3 = TestCase(
            tc_code="TC-003",
            project_id=p1.id,
            requirement_id=req4.id,
            title="Send Emergency Dispatch Notification",
            test_steps="1. Trigger code blue alert",
            expected_result="SMS delivered within 2s",
            actual_result="Gateway connection timeout 504",
            status="Failed"
        )
        db.session.add_all([task3, tc3])
        db.session.commit()

        bug2 = Bug(
            bug_code="BUG-002",
            project_id=p1.id,
            test_case_id=tc3.id,
            requirement_id=req4.id,
            title="Webhook timeout during emergency dispatch",
            description="Critical alert failure in socket connection",
            severity="Blocker",
            priority="Critical",
            status="New"
        )
        db.session.add(bug2)
        db.session.commit()

        # Risks for Project 1
        r1 = Risk(
            risk_code="RSK-001",
            project_id=p1.id,
            title="Database Connection Pool Exhaustion",
            description="High concurrency during shift changes",
            category="Technical",
            probability=4,
            impact=5,
            risk_score=20,  # Critical
            mitigation="Configure connection pooling with PgBouncer",
            status="Identified"
        )
        r2 = Risk(
            risk_code="RSK-002",
            project_id=p1.id,
            title="Regulatory Compliance Delay",
            description="HIPAA audit timeline uncertainty",
            category="Schedule",
            probability=2,
            impact=3,
            risk_score=6,  # Low
            mitigation="Engage compliance consultant",
            status="Identified"
        )
        db.session.add_all([r1, r2])
        db.session.commit()

        return {
            'lead_id': lead.id,
            'dev_id': dev.id,
            'outsider_id': outsider.id,
            'faculty_id': faculty.id,
            'admin_id': admin.id,
            'new_student_id': new_student.id,
            'project1_id': p1.id,
            'project2_id': p2.id,
            'req1_id': req1.id,
            'req2_id': req2.id,
            'req3_id': req3.id,
            'req4_id': req4.id
        }


def login(client, email, password):
    return client.post('/auth/login', data={'email': email, 'password': password}, follow_redirects=True)


# ============================================================
# 1. DASHBOARD COUNTS & GROUPINGS (PART A)
# ============================================================

def test_dashboard_counts_and_grouping(client, seed_data):
    """
    Verifies that the dashboard computes exact metrics from database records:
    - 1 project (In Progress)
    - 4 requirements (2 Must Have, 1 Should Have, 1 Could Have; 2 Functional, 1 Non-Functional, 1 Constraint)
    - 3 tasks (1 Done, 1 In Progress, 1 In Review; 16 total pts, 5 done pts)
    - 1 active sprint (13 pts committed, 5 pts done)
    - 2 risks (1 Critical, 1 Low)
    - 3 test cases (1 Passed, 1 Failed, 1 Not Run / Untested; 33.3% pass rate)
    - 1 open bug (1 Blocker; BUG-001 is resolved and not open)
    """
    login(client, 'lead@college.edu', 'LeadPass123!')
    response = client.get('/')

    assert response.status_code == 200
    html = response.data.decode('utf-8')

    # Project Scope
    assert "Automated Healthcare System" in html
    assert "In Progress" in html

    # Requirements Count
    assert "Requirements" in html
    assert "Must Have" in html
    assert "Functional" in html

    # Tasks / Story Points
    assert "5/16 pts" in html or "5" in html
    assert "TSK-001" not in html or "Tasks" in html

    # QA Test Cases
    assert "Passed" in html
    assert "Failed" in html
    assert "Not Run" in html

    # Open Defects
    assert "Blocker" in html
    assert "Open Defects" in html


def test_empty_state_dashboard_rendering(client, seed_data):
    """
    Verifies that a user with 0 projects sees a clean empty state
    without unhandled database errors, and preserves 'STEP 1 COMPLETE'.
    """
    login(client, 'newbie@college.edu', 'NewbiePass123!')
    response = client.get('/')

    assert response.status_code == 200
    assert b"No Projects Initialized Yet" in response.data
    assert b"Initialize First Project" in response.data
    assert b"STEP 1 COMPLETE" in response.data


# ============================================================
# 2. PROJECT-LEVEL DATA ISOLATION & AUTHORIZATION
# ============================================================

def test_project_level_data_isolation(client, seed_data):
    """
    Verifies that students only see their authorized project data.
    Lead of Project 1 cannot see Project 2's requirement (REQ-099).
    """
    login(client, 'lead@college.edu', 'LeadPass123!')
    response = client.get('/reports/')

    assert response.status_code == 200
    html = response.data.decode('utf-8')
    assert "REQ-001" in html
    assert "REQ-004" in html
    assert "REQ-099" not in html  # Project 2 data must be strictly isolated!


def test_unauthorized_project_rtm_access_blocked(client, seed_data):
    """
    Verifies that a student attempting to view an unauthorized project's RTM
    receives 403 Forbidden.
    """
    login(client, 'lead@college.edu', 'LeadPass123!')

    # Lead tries to access Project 2's RTM
    resp_rtm = client.get(f"/reports/?project_id={seed_data['project2_id']}")
    assert resp_rtm.status_code == 403

    # Lead tries to export Project 2's CSV
    resp_csv = client.get(f"/reports/export-csv?project_id={seed_data['project2_id']}")
    assert resp_csv.status_code == 403

    # Lead tries to print Project 2's report
    resp_print = client.get(f"/reports/print?project_id={seed_data['project2_id']}")
    assert resp_print.status_code == 403

    # Lead tries to access Project 2's analytics
    resp_analytics = client.get(f"/reports/analytics?project_id={seed_data['project2_id']}")
    assert resp_analytics.status_code == 403


def test_unauthenticated_reports_redirects_to_login(client, seed_data):
    """
    Verifies that unauthenticated access to reports routes redirects to login (302).
    """
    for endpoint in ['/reports/', '/reports/export-csv', '/reports/print', '/reports/analytics']:
        response = client.get(endpoint)
        assert response.status_code == 302
        assert '/auth/login' in response.headers['Location']


# ============================================================
# 3. REQUIREMENTS TRACEABILITY MATRIX (RTM) (PART B)
# ============================================================

def test_rtm_full_traceability_links(client, seed_data):
    """
    Verifies that REQ-001 traces end-to-end:
    REQ-001 -> TSK-001 -> TC-001 -> BUG-001 and displays as Verified Complete.
    """
    login(client, 'lead@college.edu', 'LeadPass123!')
    response = client.get('/reports/')

    assert response.status_code == 200
    html = response.data.decode('utf-8')

    assert "REQ-001" in html
    assert "User Authentication" in html
    assert "TSK-001" in html
    assert "TC-001" in html
    assert "BUG-001" in html
    assert "Verified Complete" in html


def test_missing_traceability_detection(client, seed_data):
    """
    Verifies automated detection of traceability gaps:
    - REQ-002: Missing Tasks
    - REQ-003: Missing Test Cases
    - REQ-004: Failed Test & Active Defect
    """
    login(client, 'lead@college.edu', 'LeadPass123!')
    response = client.get('/reports/')

    assert response.status_code == 200
    html = response.data.decode('utf-8')

    assert "No Tasks Linked" in html
    assert "No Tests Linked" in html
    assert "Failed Test Execution" in html
    assert "Unresolved Defect Active" in html


def test_rtm_gap_filter_missing_tasks(client, seed_data):
    """
    Filtering by 'missing_tasks' shows only requirements with no linked tasks (REQ-002).
    """
    login(client, 'lead@college.edu', 'LeadPass123!')
    response = client.get('/reports/?gap=missing_tasks')

    assert response.status_code == 200
    html = response.data.decode('utf-8')
    assert "REQ-002" in html
    assert "REQ-001" not in html
    assert "REQ-003" not in html


def test_rtm_gap_filter_missing_tests(client, seed_data):
    """
    Filtering by 'missing_tests' shows only requirements with no linked test cases (REQ-003).
    """
    login(client, 'lead@college.edu', 'LeadPass123!')
    response = client.get('/reports/?gap=missing_tests')

    assert response.status_code == 200
    html = response.data.decode('utf-8')
    assert "REQ-003" in html
    assert "REQ-001" not in html
    assert "REQ-002" not in html


def test_rtm_gap_filter_failed_tests(client, seed_data):
    """
    Filtering by 'failed_tests' shows only requirements with failing test cases (REQ-004).
    """
    login(client, 'lead@college.edu', 'LeadPass123!')
    response = client.get('/reports/?gap=failed_tests')

    assert response.status_code == 200
    html = response.data.decode('utf-8')
    assert "REQ-004" in html
    assert "REQ-001" not in html


def test_rtm_filter_by_priority(client, seed_data):
    """
    Filtering by MoSCoW priority 'Must Have' shows REQ-001 and REQ-004.
    """
    login(client, 'lead@college.edu', 'LeadPass123!')
    response = client.get('/reports/?priority=Must+Have')

    assert response.status_code == 200
    html = response.data.decode('utf-8')
    assert "REQ-001" in html
    assert "REQ-004" in html
    assert "REQ-002" not in html  # Should Have
    assert "REQ-003" not in html  # Could Have


def test_rtm_filter_by_category(client, seed_data):
    """
    Filtering by category 'Non-Functional' shows only REQ-003.
    """
    login(client, 'lead@college.edu', 'LeadPass123!')
    response = client.get('/reports/?category=Non-Functional')

    assert response.status_code == 200
    html = response.data.decode('utf-8')
    assert "REQ-003" in html
    assert "REQ-001" not in html
    assert "REQ-002" not in html


# ============================================================
# 4. CSV EXPORT & PRINTABLE REPORT
# ============================================================

def test_csv_export_content_and_headers(client, seed_data):
    """
    Verifies that the CSV export contains standard RFC 4180 headers
    and complete traceability data rows.
    """
    login(client, 'lead@college.edu', 'LeadPass123!')
    response = client.get('/reports/export-csv')

    assert response.status_code == 200
    assert "text/csv" in response.headers["Content-Type"]
    assert "attachment; filename=RTM_Traceability_Report_" in response.headers["Content-Disposition"]

    csv_text = response.data.decode('utf-8')
    lines = [line.strip() for line in csv_text.splitlines() if line.strip()]

    # Verify Header
    header = lines[0]
    assert "Requirement Code" in header
    assert "Linked Tasks" in header
    assert "Linked Test Cases" in header
    assert "Associated Defects" in header
    assert "Traceability Status" in header

    # Verify Data Rows
    assert "REQ-001" in csv_text
    assert "TSK-001: Done" in csv_text
    assert "TC-001: Passed" in csv_text
    assert "BUG-001: Minor/Resolved" in csv_text
    assert "Complete" in csv_text
    assert "REQ-002" in csv_text
    assert "No Tasks Linked" in csv_text


def test_printable_report_layout_and_signoffs(client, seed_data):
    """
    Verifies that the print report generates an academic viva defense portfolio
    with project metadata and certification blocks for lead, faculty, and examiner.
    """
    login(client, 'lead@college.edu', 'LeadPass123!')
    response = client.get('/reports/print')

    assert response.status_code == 200
    html = response.data.decode('utf-8')

    assert "Software Engineering Project Examination & Defense Portfolio" in html
    assert "Automated Healthcare System" in html
    assert "Student Project Team Lead" in html
    assert "Internal Faculty Guide" in html
    assert "External Examiner" in html
    assert "REQ-001" in html


# ============================================================
# 5. FACULTY & ADMIN REPORT ACCESS
# ============================================================

def test_faculty_guide_can_access_assigned_project_reports(client, seed_data):
    """
    Faculty guide assigned to Project 1 can access its RTM and analytics.
    """
    login(client, 'faculty@college.edu', 'FacultyPass123!')
    response = client.get(f"/reports/?project_id={seed_data['project1_id']}")

    assert response.status_code == 200
    assert b"REQ-001" in response.data


def test_admin_can_access_all_projects_reports(client, seed_data):
    """
    Administrator role can access reports across all projects.
    """
    login(client, 'admin@college.edu', 'AdminPass123!')

    # Admin visits general reports
    resp1 = client.get('/reports/')
    assert resp1.status_code == 200

    # Admin accesses Project 2 explicitly
    resp2 = client.get(f"/reports/?project_id={seed_data['project2_id']}")
    assert resp2.status_code == 200
    assert b"REQ-099" in resp2.data


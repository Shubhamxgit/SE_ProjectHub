"""
QA Testing & Bug Tracking Blueprint Routes (Module 8)
-----------------------------------------------------
Implements Software Quality Assurance and Defect Lifecycle:
1. Test Case authoring with preconditions, steps, expected results, and requirement links.
2. Test execution recording (Untested, Passed, Failed, Blocked) with actual result timestamps.
3. Automated Defect Creation: When a test execution fails, a linked Bug is automatically created.
4. Bug severity (Trivial, Minor, Major, Blocker) and resolution lifecycle.
5. Retesting workflow for resolved defects.
"""

from datetime import datetime, timezone
from flask import render_template, redirect, url_for, flash, request, abort, session
from app import db
from app.models import TestCase, Bug, Requirement, Task, Project
from app.blueprints.qa import qa_bp
from app.blueprints.auth.utils import login_required, active_project_required

VALID_TEST_STATUSES = ['Untested', 'Passed', 'Failed', 'Blocked']
VALID_BUG_SEVERITIES = ['Trivial', 'Minor', 'Major', 'Blocker']
VALID_BUG_PRIORITIES = ['Low', 'Medium', 'High', 'Critical']
VALID_BUG_STATUSES = ['New', 'Assigned', 'In Progress', 'Resolved', 'Closed']


@qa_bp.route('/')
@login_required
@active_project_required
def index(project: Project):
    """
    Renders the QA Workspace with two primary views: Test Cases and Bug Defect Tracker.
    """
    test_cases = project.test_cases.order_by(TestCase.id.asc()).all()
    bugs = project.bugs.order_by(Bug.id.desc()).all()

    # QA Metrics
    total_tests = len(test_cases)
    passed_tests = sum(1 for tc in test_cases if tc.status == 'Passed')
    failed_tests = sum(1 for tc in test_cases if tc.status == 'Failed')
    blocked_tests = sum(1 for tc in test_cases if tc.status == 'Blocked')
    pass_rate = round((passed_tests / total_tests * 100), 1) if total_tests > 0 else 0

    open_bugs = sum(1 for b in bugs if b.status not in ['Resolved', 'Closed'])
    blocker_bugs = sum(1 for b in bugs if b.severity == 'Blocker' and b.status not in ['Resolved', 'Closed'])

    active_tab = request.args.get('tab', 'tests')

    return render_template(
        'qa/index.html',
        project=project,
        test_cases=test_cases,
        bugs=bugs,
        total_tests=total_tests,
        passed_tests=passed_tests,
        failed_tests=failed_tests,
        blocked_tests=blocked_tests,
        pass_rate=pass_rate,
        open_bugs=open_bugs,
        blocker_bugs=blocker_bugs,
        active_tab=active_tab,
        can_manage=project.can_manage_team(session.get('user_id'))
    )


# ============================================================
# TEST CASES MANAGEMENT
# ============================================================

@qa_bp.route('/test-cases/create', methods=['GET', 'POST'])
@login_required
@active_project_required
def create_test_case(project: Project):
    """
    Author a new software test case linked to a functional requirement.
    """
    requirements = project.requirements.all()

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        requirement_id = request.form.get('requirement_id', type=int)
        pre_conditions = request.form.get('pre_conditions', '').strip()
        test_steps = request.form.get('test_steps', '').strip()
        expected_result = request.form.get('expected_result', '').strip()

        if not title or len(title) < 3 or len(title) > 150:
            flash("Test case title must be between 3 and 150 characters.", "warning")
            return render_template('qa/test_case_form.html', project=project, requirements=requirements, title=title, pre_conditions=pre_conditions, test_steps=test_steps, expected_result=expected_result), 400

        if not test_steps or not expected_result:
            flash("Test steps and expected results are required.", "warning")
            return render_template('qa/test_case_form.html', project=project, requirements=requirements, title=title, pre_conditions=pre_conditions, test_steps=test_steps, expected_result=expected_result), 400

        # Auto-generate TC-XXX code
        count = project.test_cases.count() + 1
        tc_code = f"TC-{count:03d}"
        while project.test_cases.filter_by(tc_code=tc_code).first():
            count += 1
            tc_code = f"TC-{count:03d}"

        new_tc = TestCase(
            tc_code=tc_code,
            project_id=project.id,
            requirement_id=requirement_id if requirement_id else None,
            title=title,
            pre_conditions=pre_conditions or None,
            test_steps=test_steps,
            expected_result=expected_result,
            status='Untested'
        )

        try:
            db.session.add(new_tc)
            db.session.commit()
            flash(f"Test Case '{tc_code}: {title}' added to test suite.", "success")
            return redirect(url_for('qa.index', project_id=project.id, tab='tests'))
        except Exception:
            db.session.rollback()
            flash("Error creating test case.", "danger")
            return render_template('qa/test_case_form.html', project=project, requirements=requirements), 500

    return render_template('qa/test_case_form.html', project=project, requirements=requirements)


@qa_bp.route('/test-cases/<int:tc_id>/execute', methods=['GET', 'POST'])
@login_required
@active_project_required
def execute_test_case(project: Project, tc_id: int):
    """
    Execute a test case: record actual result and Pass/Fail status.
    Key SE Principle: If a test Fails, automatically create a linked Bug!
    """
    tc = db.session.get(TestCase, tc_id)
    if not tc or tc.project_id != project.id:
        abort(404)

    user_id = session.get('user_id')

    if request.method == 'POST':
        status = request.form.get('status', 'Passed').strip()
        actual_result = request.form.get('actual_result', '').strip()
        create_bug_auto = request.form.get('create_bug_auto') == 'yes' or status == 'Failed'

        if status not in VALID_TEST_STATUSES:
            status = 'Passed'

        tc.status = status
        tc.actual_result = actual_result or ("Execution verified with status " + status)
        tc.executed_by = user_id
        tc.executed_at = datetime.now(timezone.utc)

        created_bug_msg = ""
        # Automatically generate linked bug if test failed
        if status == 'Failed' and create_bug_auto:
            # Check if there is already an active bug for this test case
            existing_bug = project.bugs.filter_by(test_case_id=tc.id).filter(Bug.status.notin_(['Resolved', 'Closed'])).first()
            if not existing_bug:
                count = project.bugs.count() + 1
                bug_code = f"BUG-{count:03d}"
                while project.bugs.filter_by(bug_code=bug_code).first():
                    count += 1
                    bug_code = f"BUG-{count:03d}"

                new_bug = Bug(
                    bug_code=bug_code,
                    project_id=project.id,
                    test_case_id=tc.id,
                    requirement_id=tc.requirement_id,
                    title=f"Defect discovered during {tc.tc_code}: {tc.title}",
                    description=f"Automated bug report generated from failed test execution.\n\nTest Steps:\n{tc.test_steps}\n\nExpected Result:\n{tc.expected_result}\n\nActual Result:\n{tc.actual_result}",
                    severity='Major',
                    priority='High',
                    status='New',
                    reported_by=user_id
                )
                db.session.add(new_bug)
                created_bug_msg = f" Linked defect '{bug_code}' logged automatically."

        try:
            db.session.commit()
            flash(f"Test Case '{tc.tc_code}' executed: Marked as {status}.{created_bug_msg}", "success" if status == 'Passed' else "warning")
            return redirect(url_for('qa.index', project_id=project.id, tab='tests'))
        except Exception:
            db.session.rollback()
            flash("Error recording test execution.", "danger")
            return render_template('qa/execute.html', project=project, tc=tc), 500

    return render_template('qa/execute.html', project=project, tc=tc)


@qa_bp.route('/test-cases/<int:tc_id>/delete', methods=['POST'])
@login_required
@active_project_required
def delete_test_case(project: Project, tc_id: int):
    """Delete a test case."""
    tc = db.session.get(TestCase, tc_id)
    if not tc or tc.project_id != project.id:
        abort(404)

    user_id = session.get('user_id')
    if not project.can_edit(user_id):
        flash("Access Denied: Only project leads can delete test cases.", "danger")
        abort(403)

    code = tc.tc_code
    try:
        db.session.delete(tc)
        db.session.commit()
        flash(f"Test Case '{code}' deleted.", "info")
    except Exception:
        db.session.rollback()
        flash("Failed to delete test case.", "danger")

    return redirect(url_for('qa.index', project_id=project.id, tab='tests'))


# ============================================================
# BUG DEFECT TRACKING
# ============================================================

@qa_bp.route('/bugs/create', methods=['GET', 'POST'])
@login_required
@active_project_required
def create_bug(project: Project):
    """
    Manually log a software bug or defect.
    """
    requirements = project.requirements.all()
    tasks = project.tasks.all()
    test_cases = project.test_cases.all()
    members = project.members.all()
    user_id = session.get('user_id')

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        severity = request.form.get('severity', 'Major').strip()
        priority = request.form.get('priority', 'Medium').strip()
        assigned_to_id = request.form.get('assigned_to', type=int)
        requirement_id = request.form.get('requirement_id', type=int)
        task_id = request.form.get('task_id', type=int)
        test_case_id = request.form.get('test_case_id', type=int)

        if not title or len(title) < 3 or len(title) > 150:
            flash("Bug title must be between 3 and 150 characters.", "warning")
            return render_template('qa/bug_form.html', project=project, requirements=requirements, tasks=tasks, test_cases=test_cases, members=members), 400

        if not description:
            flash("Please supply steps to reproduce and defect symptoms.", "warning")
            return render_template('qa/bug_form.html', project=project, requirements=requirements, tasks=tasks, test_cases=test_cases, members=members), 400

        if severity not in VALID_BUG_SEVERITIES:
            severity = 'Major'
        if priority not in VALID_BUG_PRIORITIES:
            priority = 'Medium'

        # Auto-generate BUG-XXX code
        count = project.bugs.count() + 1
        bug_code = f"BUG-{count:03d}"
        while project.bugs.filter_by(bug_code=bug_code).first():
            count += 1
            bug_code = f"BUG-{count:03d}"

        new_bug = Bug(
            bug_code=bug_code,
            project_id=project.id,
            test_case_id=test_case_id if test_case_id else None,
            task_id=task_id if task_id else None,
            requirement_id=requirement_id if requirement_id else None,
            title=title,
            description=description,
            severity=severity,
            priority=priority,
            status='New',
            reported_by=user_id,
            assigned_to=assigned_to_id if assigned_to_id else None
        )

        try:
            db.session.add(new_bug)
            db.session.commit()
            flash(f"Bug '{bug_code}: {title}' logged into defect register.", "warning")
            return redirect(url_for('qa.index', project_id=project.id, tab='bugs'))
        except Exception:
            db.session.rollback()
            flash("Error creating bug report.", "danger")
            return render_template('qa/bug_form.html', project=project, requirements=requirements, tasks=tasks, test_cases=test_cases, members=members), 500

    return render_template('qa/bug_form.html', project=project, requirements=requirements, tasks=tasks, test_cases=test_cases, members=members)


@qa_bp.route('/bugs/<int:bug_id>/edit', methods=['GET', 'POST'])
@login_required
@active_project_required
def edit_bug(project: Project, bug_id: int):
    """
    Update bug severity, status (Resolved, Closed), or assigned developer.
    """
    bug = db.session.get(Bug, bug_id)
    if not bug or bug.project_id != project.id:
        abort(404)

    requirements = project.requirements.all()
    tasks = project.tasks.all()
    test_cases = project.test_cases.all()
    members = project.members.all()

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        severity = request.form.get('severity', bug.severity).strip()
        priority = request.form.get('priority', bug.priority).strip()
        status = request.form.get('status', bug.status).strip()
        assigned_to_id = request.form.get('assigned_to', type=int)

        if not title or len(title) < 3 or len(title) > 150:
            flash("Bug title must be between 3 and 150 characters.", "warning")
            return render_template('qa/bug_edit.html', project=project, bug=bug, members=members), 400

        if not description:
            flash("Description cannot be empty.", "warning")
            return render_template('qa/bug_edit.html', project=project, bug=bug, members=members), 400

        bug.title = title
        bug.description = description
        if severity in VALID_BUG_SEVERITIES:
            bug.severity = severity
        if priority in VALID_BUG_PRIORITIES:
            bug.priority = priority
        if status in VALID_BUG_STATUSES:
            bug.status = status
        bug.assigned_to = assigned_to_id if assigned_to_id else None

        try:
            db.session.commit()
            retest_note = ""
            if status == 'Resolved' and bug.test_case:
                retest_note = f" Linked test case '{bug.test_case.tc_code}' is ready for retesting."

            flash(f"Defect '{bug.bug_code}' updated to status '{status}'.{retest_note}", "success")
            return redirect(url_for('qa.index', project_id=project.id, tab='bugs'))
        except Exception:
            db.session.rollback()
            flash("Error updating defect record.", "danger")
            return render_template('qa/bug_edit.html', project=project, bug=bug, members=members), 500

    return render_template('qa/bug_edit.html', project=project, bug=bug, members=members)


@qa_bp.route('/bugs/<int:bug_id>/delete', methods=['POST'])
@login_required
@active_project_required
def delete_bug(project: Project, bug_id: int):
    """Delete a bug report."""
    bug = db.session.get(Bug, bug_id)
    if not bug or bug.project_id != project.id:
        abort(404)

    user_id = session.get('user_id')
    if not project.can_edit(user_id):
        flash("Access Denied: Only project leads can delete defect records.", "danger")
        abort(403)

    code = bug.bug_code
    try:
        db.session.delete(bug)
        db.session.commit()
        flash(f"Bug '{code}' deleted from register.", "info")
    except Exception:
        db.session.rollback()
        flash("Failed to delete bug.", "danger")

    return redirect(url_for('qa.index', project_id=project.id, tab='bugs'))

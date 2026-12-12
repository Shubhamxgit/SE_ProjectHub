"""
SE ProjectHub - Reports & Analytics Utilities (Step 5)
------------------------------------------------------
Provides analytics aggregations and Requirements Traceability Matrix (RTM)
engine for academic project evaluation, verification, and defense.
"""

import csv
import io
from sqlalchemy import or_
from app import db
from app.models import User, Project, ProjectMember, Requirement, Task, Sprint, Risk, TestCase, Bug


def get_authorized_projects(user_id: int):
    """
    Returns the list of projects a user is authorized to view.
    - Administrator: can view all system projects.
    - Faculty & Student: only projects they created or are assigned members of.
    """
    user = db.session.get(User, user_id)
    if not user:
        return []
    if user.is_admin():
        return Project.query.order_by(Project.created_at.desc()).all()
    return Project.query.filter(
        or_(
            Project.created_by == user_id,
            Project.members.any(ProjectMember.user_id == user_id)
        )
    ).order_by(Project.created_at.desc()).all()


def get_dashboard_metrics(user_id: int, project_id: int | None = None):
    """
    Calculates comprehensive project-management metrics across authorized project(s):
    1. Total projects & status breakdown (Planning, In Progress, Under Review, Completed)
    2. Requirements count, grouped by type (category) and MoSCoW priority
    3. Tasks count, grouped by Kanban status, total & completed story points
    4. Sprint progress, committed points, completed points, average velocity
    5. Risks count, grouped by severity level (Low, Medium, High, Critical)
    6. QA test cases grouped by Passed, Failed, and Not Run (Untested, Blocked)
    7. Open bugs grouped by severity and status
    """
    user_projects = get_authorized_projects(user_id)
    authorized_ids = [p.id for p in user_projects]

    selected_project = None
    if project_id is not None:
        try:
            pid = int(project_id)
        except (ValueError, TypeError):
            return None
        if pid not in authorized_ids:
            return None  # Unauthorized access attempt
        selected_project = db.session.get(Project, pid)
        if not selected_project:
            return None
        active_ids = [pid]
    else:
        active_ids = authorized_ids

    # Empty state handling
    if not active_ids:
        return {
            'has_projects': False,
            'user_projects': user_projects,
            'selected_project': None,
            'projects_count': 0,
            'projects_by_status': {'Planning': 0, 'In Progress': 0, 'Under Review': 0, 'Completed': 0},
            'requirements_count': 0,
            'requirements_by_type': {'Functional': 0, 'Non-Functional': 0, 'Constraint': 0},
            'requirements_by_priority': {'Must Have': 0, 'Should Have': 0, 'Could Have': 0, "Won't Have": 0},
            'tasks_count': 0,
            'tasks_by_status': {'Backlog': 0, 'To Do': 0, 'In Progress': 0, 'In Review': 0, 'Done': 0},
            'total_story_points': 0,
            'completed_story_points': 0,
            'sprints_count': 0,
            'active_sprints_count': 0,
            'completed_sprints_count': 0,
            'sprint_total_points': 0,
            'sprint_completed_points': 0,
            'sprint_progress_pct': 0,
            'average_velocity': 0.0,
            'risks_count': 0,
            'open_risks_count': 0,
            'risks_by_level': {'Low': 0, 'Medium': 0, 'High': 0, 'Critical': 0},
            'tests_count': 0,
            'tests_passed': 0,
            'tests_failed': 0,
            'tests_not_run': 0,
            'tests_blocked': 0,
            'pass_rate': 0.0,
            'bugs_count': 0,
            'open_bugs_count': 0,
            'bugs_by_severity': {'Blocker': 0, 'Major': 0, 'Minor': 0, 'Trivial': 0},
            'bugs_by_status': {'New': 0, 'Assigned': 0, 'In Progress': 0, 'Resolved': 0, 'Closed': 0}
        }

    # 1. Projects breakdown
    target_projects = [p for p in user_projects if p.id in active_ids]
    projects_by_status = {'Planning': 0, 'In Progress': 0, 'Under Review': 0, 'Completed': 0}
    for p in target_projects:
        projects_by_status[p.status] = projects_by_status.get(p.status, 0) + 1

    # 2. Requirements breakdown
    reqs = Requirement.query.filter(Requirement.project_id.in_(active_ids)).all()
    requirements_by_type = {'Functional': 0, 'Non-Functional': 0, 'Constraint': 0}
    requirements_by_priority = {'Must Have': 0, 'Should Have': 0, 'Could Have': 0, "Won't Have": 0}
    for r in reqs:
        requirements_by_type[r.category] = requirements_by_type.get(r.category, 0) + 1
        requirements_by_priority[r.priority] = requirements_by_priority.get(r.priority, 0) + 1

    # 3. Tasks breakdown
    tasks = Task.query.filter(Task.project_id.in_(active_ids)).all()
    tasks_by_status = {'Backlog': 0, 'To Do': 0, 'In Progress': 0, 'In Review': 0, 'Done': 0}
    total_story_points = 0
    completed_story_points = 0
    for t in tasks:
        tasks_by_status[t.status] = tasks_by_status.get(t.status, 0) + 1
        pts = t.story_points or 0
        total_story_points += pts
        if t.status == 'Done':
            completed_story_points += pts

    # 4. Sprint metrics
    sprints = Sprint.query.filter(Sprint.project_id.in_(active_ids)).all()
    active_sprints = [s for s in sprints if s.status == 'Active']
    completed_sprints = [s for s in sprints if s.status == 'Completed']
    sprint_total_points = sum(s.total_points for s in sprints)
    sprint_completed_points = sum(s.completed_points for s in sprints)
    sprint_progress_pct = int((sprint_completed_points / sprint_total_points) * 100) if sprint_total_points > 0 else 0
    total_completed_sprint_pts = sum(s.completed_points for s in completed_sprints)
    average_velocity = round(total_completed_sprint_pts / len(completed_sprints), 1) if completed_sprints else 0.0

    # 5. Risk metrics
    risks = Risk.query.filter(Risk.project_id.in_(active_ids)).all()
    risks_by_level = {'Low': 0, 'Medium': 0, 'High': 0, 'Critical': 0}
    open_risks_count = 0
    for r in risks:
        lvl = r.level
        risks_by_level[lvl] = risks_by_level.get(lvl, 0) + 1
        if r.status != 'Closed':
            open_risks_count += 1

    # 6. QA Test Case metrics
    tests = TestCase.query.filter(TestCase.project_id.in_(active_ids)).all()
    tests_passed = sum(1 for tc in tests if tc.status == 'Passed')
    tests_failed = sum(1 for tc in tests if tc.status == 'Failed')
    tests_not_run = sum(1 for tc in tests if tc.status == 'Untested')
    tests_blocked = sum(1 for tc in tests if tc.status == 'Blocked')
    pass_rate = round((tests_passed / len(tests)) * 100, 1) if tests else 0.0

    # 7. Bugs metrics
    bugs = Bug.query.filter(Bug.project_id.in_(active_ids)).all()
    bugs_by_severity = {'Blocker': 0, 'Major': 0, 'Minor': 0, 'Trivial': 0}
    bugs_by_status = {'New': 0, 'Assigned': 0, 'In Progress': 0, 'Resolved': 0, 'Closed': 0}
    open_bugs_count = 0
    for b in bugs:
        bugs_by_status[b.status] = bugs_by_status.get(b.status, 0) + 1
        if b.status not in ['Resolved', 'Closed']:
            open_bugs_count += 1
            bugs_by_severity[b.severity] = bugs_by_severity.get(b.severity, 0) + 1

    return {
        'has_projects': True,
        'user_projects': user_projects,
        'selected_project': selected_project,
        'projects_count': len(target_projects),
        'projects_by_status': projects_by_status,
        'requirements_count': len(reqs),
        'requirements_by_type': requirements_by_type,
        'requirements_by_priority': requirements_by_priority,
        'tasks_count': len(tasks),
        'tasks_by_status': tasks_by_status,
        'total_story_points': total_story_points,
        'completed_story_points': completed_story_points,
        'sprints_count': len(sprints),
        'active_sprints_count': len(active_sprints),
        'completed_sprints_count': len(completed_sprints),
        'sprint_total_points': sprint_total_points,
        'sprint_completed_points': sprint_completed_points,
        'sprint_progress_pct': sprint_progress_pct,
        'average_velocity': average_velocity,
        'risks_count': len(risks),
        'open_risks_count': open_risks_count,
        'risks_by_level': risks_by_level,
        'tests_count': len(tests),
        'tests_passed': tests_passed,
        'tests_failed': tests_failed,
        'tests_not_run': tests_not_run,
        'tests_blocked': tests_blocked,
        'pass_rate': pass_rate,
        'bugs_count': len(bugs),
        'open_bugs_count': open_bugs_count,
        'bugs_by_severity': bugs_by_severity,
        'bugs_by_status': bugs_by_status
    }


def build_rtm_matrix(
    user_id: int,
    project_id: int | None = None,
    category: str | None = None,
    priority: str | None = None,
    status: str | None = None,
    gap_filter: str | None = None
):
    """
    Constructs the Requirements Traceability Matrix (RTM):
    Requirement -> Task -> Test Case -> Bug

    Validates project authorization, handles filters, and identifies:
    - Requirements with no linked tasks
    - Requirements with no linked test cases
    - Failed test case executions
    - Unresolved bugs
    - Traceability gaps and overall health metrics
    """
    user_projects = get_authorized_projects(user_id)
    authorized_ids = [p.id for p in user_projects]

    if not authorized_ids:
        return {
            'has_projects': False,
            'rows': [],
            'summary': {
                'total_reqs': 0, 'displayed_reqs': 0, 'reqs_with_tasks': 0,
                'task_coverage_pct': 0.0, 'reqs_with_tests': 0, 'test_coverage_pct': 0.0,
                'reqs_with_failed_tests': 0, 'reqs_with_unresolved_bugs': 0,
                'fully_traced_count': 0, 'health_pct': 0.0
            },
            'selected_project': None,
            'user_projects': []
        }

    selected_project = None
    if project_id is not None:
        try:
            pid = int(project_id)
        except (ValueError, TypeError):
            return None
        if pid not in authorized_ids:
            return None  # Unauthorized
        selected_project = db.session.get(Project, pid)
        if not selected_project:
            return None
        active_ids = [pid]
    else:
        active_ids = authorized_ids
        if len(user_projects) == 1:
            selected_project = user_projects[0]

    query = Requirement.query.filter(Requirement.project_id.in_(active_ids))

    if category and category.strip():
        query = query.filter(Requirement.category == category.strip())
    if priority and priority.strip():
        query = query.filter(Requirement.priority == priority.strip())
    if status and status.strip():
        query = query.filter(Requirement.status == status.strip())

    requirements = query.order_by(Requirement.project_id.asc(), Requirement.id.asc()).all()

    matrix_rows = []
    total_reqs = len(requirements)
    reqs_with_tasks = 0
    reqs_with_tests = 0
    reqs_with_failed_tests = 0
    reqs_with_unresolved_bugs = 0
    fully_traced_count = 0

    for req in requirements:
        linked_tasks = req.tasks.all()
        linked_test_cases = req.test_cases.all()

        # Associated defects: directly linked to req, or linked via tasks, or linked via test cases
        bug_dict = {}
        for b in req.bugs.all():
            bug_dict[b.id] = b
        for t in linked_tasks:
            for b in t.bugs.all():
                bug_dict[b.id] = b
        for tc in linked_test_cases:
            for b in tc.bugs.all():
                bug_dict[b.id] = b
        associated_bugs = list(bug_dict.values())

        # Traceability & Gap analysis
        has_tasks = len(linked_tasks) > 0
        has_tests = len(linked_test_cases) > 0
        has_failed_tests = any(tc.status == 'Failed' for tc in linked_test_cases)
        has_unresolved_bugs = any(b.status not in ['Resolved', 'Closed'] for b in associated_bugs)

        gaps = []
        if not has_tasks:
            gaps.append('No Tasks Linked')
        if not has_tests:
            gaps.append('No Test Cases Linked')
        if has_failed_tests:
            gaps.append('Failed Test Execution')
        if has_unresolved_bugs:
            gaps.append('Unresolved Defect Active')

        is_complete = has_tasks and has_tests and (not has_failed_tests) and (not has_unresolved_bugs)

        if has_tasks:
            reqs_with_tasks += 1
        if has_tests:
            reqs_with_tests += 1
        if has_failed_tests:
            reqs_with_failed_tests += 1
        if has_unresolved_bugs:
            reqs_with_unresolved_bugs += 1
        if is_complete:
            fully_traced_count += 1

        row = {
            'requirement': req,
            'tasks': linked_tasks,
            'test_cases': linked_test_cases,
            'bugs': associated_bugs,
            'has_tasks': has_tasks,
            'has_tests': has_tests,
            'has_failed_tests': has_failed_tests,
            'has_unresolved_bugs': has_unresolved_bugs,
            'is_complete': is_complete,
            'gaps': gaps
        }

        # Gap filters
        if gap_filter == 'missing_tasks' and has_tasks:
            continue
        if gap_filter == 'missing_tests' and has_tests:
            continue
        if gap_filter == 'failed_tests' and not has_failed_tests:
            continue
        if gap_filter == 'unresolved_bugs' and not has_unresolved_bugs:
            continue
        if gap_filter == 'with_gaps' and len(gaps) == 0:
            continue
        if gap_filter == 'complete' and not is_complete:
            continue

        matrix_rows.append(row)

    task_coverage_pct = round((reqs_with_tasks / total_reqs * 100), 1) if total_reqs > 0 else 0.0
    test_coverage_pct = round((reqs_with_tests / total_reqs * 100), 1) if total_reqs > 0 else 0.0
    health_pct = round((fully_traced_count / total_reqs * 100), 1) if total_reqs > 0 else 0.0

    summary = {
        'total_reqs': total_reqs,
        'displayed_reqs': len(matrix_rows),
        'reqs_with_tasks': reqs_with_tasks,
        'task_coverage_pct': task_coverage_pct,
        'reqs_with_tests': reqs_with_tests,
        'test_coverage_pct': test_coverage_pct,
        'reqs_with_failed_tests': reqs_with_failed_tests,
        'reqs_with_unresolved_bugs': reqs_with_unresolved_bugs,
        'fully_traced_count': fully_traced_count,
        'health_pct': health_pct
    }

    return {
        'has_projects': True,
        'rows': matrix_rows,
        'summary': summary,
        'selected_project': selected_project,
        'user_projects': user_projects
    }


def generate_rtm_csv(matrix_data: dict) -> str:
    """
    Generates a RFC 4180 compliant CSV string from RTM matrix data.
    """
    output = io.StringIO()
    writer = csv.writer(output)

    # Header Row
    writer.writerow([
        'Project',
        'Requirement Code',
        'Requirement Title',
        'Category / Type',
        'MoSCoW Priority',
        'Requirement Status',
        'Linked Tasks (Code: Status)',
        'Linked Test Cases (Code: Status)',
        'Associated Defects (Code: Severity/Status)',
        'Traceability Status',
        'Identified Traceability Gaps'
    ])

    for row in matrix_data.get('rows', []):
        req = row['requirement']
        project_name = req.project.title if req.project else 'N/A'

        tasks_str = '; '.join(f"{t.task_code}: {t.status}" for t in row['tasks']) or 'None'
        tests_str = '; '.join(f"{tc.tc_code}: {tc.status}" for tc in row['test_cases']) or 'None'
        bugs_str = '; '.join(f"{b.bug_code}: {b.severity}/{b.status}" for b in row['bugs']) or 'None'
        trace_status = 'Complete' if row['is_complete'] else 'Gaps Identified'
        gaps_str = '; '.join(row['gaps']) if row['gaps'] else 'None'

        writer.writerow([
            project_name,
            req.req_code,
            req.title,
            req.category,
            req.priority,
            req.status,
            tasks_str,
            tests_str,
            bugs_str,
            trace_status,
            gaps_str
        ])

    return output.getvalue()


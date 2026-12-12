"""
Main Blueprint Routes (Step 5)
------------------------------
Handles the root homepage, system architecture overview, and
live project management analytics dashboard.
"""

from flask import render_template, session, request, flash
from app.blueprints.main import main_bp
from app.blueprints.reports.utils import get_dashboard_metrics


@main_bp.route('/')
def index():
    """
    Renders the root dashboard:
    - Authenticated users: live Project Management Metrics, status breakdowns,
      Kanban progress, QA pass rates, defect tracking, and sprint velocities.
    - Unauthenticated guests: public architecture overview, syllabus alignment,
      and foundational system specs.
    """
    user_id = session.get('user_id')
    metrics = None

    if user_id:
        project_id_arg = request.args.get('project_id', type=int)
        metrics = get_dashboard_metrics(user_id, project_id=project_id_arg)
        if metrics is None and project_id_arg is not None:
            flash("Specified project was not found or access is restricted.", "warning")
            metrics = get_dashboard_metrics(user_id)

    # System modules catalog for academic viva syllabus tracking
    modules = [
        {
            'id': 1,
            'name': 'User Registration & Auth',
            'icon': 'bi-shield-lock',
            'desc': 'Secure authentication, Scrypt hashing, session security, and role-based permissions.',
            'status': 'Complete (Step 2)',
            'badge': 'bg-success'
        },
        {
            'id': 2,
            'name': 'Project Management',
            'icon': 'bi-folder2-open',
            'desc': 'Create, edit, and organize academic software projects with timeline and repo links.',
            'status': 'Complete (Step 3)',
            'badge': 'bg-success'
        },
        {
            'id': 3,
            'name': 'Team Management',
            'icon': 'bi-people',
            'desc': 'Assign project roles: Team Lead, Developer, Tester, and Faculty Guide.',
            'status': 'Complete (Step 3)',
            'badge': 'bg-success'
        },
        {
            'id': 4,
            'name': 'Requirements Management',
            'icon': 'bi-card-checklist',
            'desc': 'MoSCoW prioritization (Must, Should, Could, Won\'t) and SRS catalog.',
            'status': 'Complete (Step 4)',
            'badge': 'bg-success'
        },
        {
            'id': 5,
            'name': 'Agile Kanban Board',
            'icon': 'bi-kanban',
            'desc': 'Visual task board with story points estimation and workflow stages.',
            'status': 'Complete (Step 4)',
            'badge': 'bg-success'
        },
        {
            'id': 6,
            'name': 'Sprint Management',
            'icon': 'bi-arrow-repeat',
            'desc': 'Sprint planning cycles, milestone dates, goals, and sprint velocity tracking.',
            'status': 'Complete (Step 4)',
            'badge': 'bg-success'
        },
        {
            'id': 7,
            'name': 'Risk Management',
            'icon': 'bi-exclamation-triangle',
            'desc': 'Software risk register with automated Risk Score calculation (P x I) and matrix.',
            'status': 'Complete (Step 4)',
            'badge': 'bg-success'
        },
        {
            'id': 8,
            'name': 'Software Testing & Bugs',
            'icon': 'bi-bug',
            'desc': 'Test case authoring, execution results, and automated defect defect linkage.',
            'status': 'Complete (Step 4)',
            'badge': 'bg-success'
        },
        {
            'id': 9,
            'name': 'Progress Dashboard',
            'icon': 'bi-speedometer2',
            'desc': 'Real-time project health metrics, sprint velocity, and visual Chart.js graphs.',
            'status': 'Active (Step 5)',
            'badge': 'bg-primary'
        },
        {
            'id': 10,
            'name': 'Reports & Analytics',
            'icon': 'bi-file-earmark-bar-graph',
            'desc': 'Requirements Traceability Matrix (RTM) and exportable academic evaluation report.',
            'status': 'Active (Step 5)',
            'badge': 'bg-primary'
        }
    ]

    return render_template(
        'main/index.html',
        modules=modules,
        metrics=metrics
    )

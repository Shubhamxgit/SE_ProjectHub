"""
Reports and Analytics Blueprint Routes (Step 5)
-----------------------------------------------
Handles:
1. Requirements Traceability Matrix (RTM) - Req -> Task -> Test -> Bug.
2. Printable academic evaluation defense reports.
3. CSV export for software engineering audits.
4. Project health analytics and metrics.
"""

from datetime import datetime, timezone
from flask import render_template, request, session, abort, Response, redirect, url_for, flash
from app.blueprints.reports import reports_bp
from app.blueprints.auth.utils import login_required
from app.blueprints.reports.utils import (
    get_authorized_projects,
    get_dashboard_metrics,
    build_rtm_matrix,
    generate_rtm_csv
)


@reports_bp.route('/')
@reports_bp.route('/rtm')
@login_required
def index():
    """
    Renders the Requirements Traceability Matrix (RTM) report.
    Supports filtering by project, requirement type (category), priority, status, and gaps.
    """
    user_id = session.get('user_id')
    project_id_arg = request.args.get('project_id', type=int)
    category = request.args.get('category', '').strip() or None
    priority = request.args.get('priority', '').strip() or None
    status = request.args.get('status', '').strip() or None
    gap_filter = request.args.get('gap', '').strip() or None

    matrix_data = build_rtm_matrix(
        user_id=user_id,
        project_id=project_id_arg,
        category=category,
        priority=priority,
        status=status,
        gap_filter=gap_filter
    )

    if matrix_data is None:
        flash("Access Denied: You are not authorized to view reports for this project.", "danger")
        abort(403)

    return render_template(
        'reports/index.html',
        matrix=matrix_data,
        selected_project_id=project_id_arg,
        selected_category=category,
        selected_priority=priority,
        selected_status=status,
        selected_gap=gap_filter,
        current_date=datetime.now(timezone.utc).strftime("%B %d, %Y")
    )


@reports_bp.route('/export-csv')
@reports_bp.route('/rtm/csv')
@login_required
def export_csv():
    """
    Generates and downloads an RFC 4180 CSV export of the Requirements Traceability Matrix.
    """
    user_id = session.get('user_id')
    project_id_arg = request.args.get('project_id', type=int)
    category = request.args.get('category', '').strip() or None
    priority = request.args.get('priority', '').strip() or None
    status = request.args.get('status', '').strip() or None
    gap_filter = request.args.get('gap', '').strip() or None

    matrix_data = build_rtm_matrix(
        user_id=user_id,
        project_id=project_id_arg,
        category=category,
        priority=priority,
        status=status,
        gap_filter=gap_filter
    )

    if matrix_data is None:
        abort(403)

    csv_content = generate_rtm_csv(matrix_data)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    filename = f"RTM_Traceability_Report_{timestamp}.csv"

    return Response(
        csv_content,
        mimetype="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename={filename}",
            "Content-Type": "text/csv; charset=utf-8"
        }
    )


@reports_bp.route('/print')
@reports_bp.route('/rtm/print')
@login_required
def print_report():
    """
    Renders an academic project defense print layout for viva evaluation.
    """
    user_id = session.get('user_id')
    project_id_arg = request.args.get('project_id', type=int)
    category = request.args.get('category', '').strip() or None
    priority = request.args.get('priority', '').strip() or None
    status = request.args.get('status', '').strip() or None
    gap_filter = request.args.get('gap', '').strip() or None

    matrix_data = build_rtm_matrix(
        user_id=user_id,
        project_id=project_id_arg,
        category=category,
        priority=priority,
        status=status,
        gap_filter=gap_filter
    )

    if matrix_data is None:
        abort(403)

    return render_template(
        'reports/print.html',
        matrix=matrix_data,
        selected_project=matrix_data.get('selected_project'),
        evaluation_date=datetime.now(timezone.utc).strftime("%d %B %Y")
    )


@reports_bp.route('/analytics')
@login_required
def analytics():
    """
    Renders dedicated project health metrics and executive viva summary.
    """
    user_id = session.get('user_id')
    project_id_arg = request.args.get('project_id', type=int)

    metrics = get_dashboard_metrics(user_id=user_id, project_id=project_id_arg)
    if metrics is None:
        flash("Access Denied: You are not authorized to view analytics for this project.", "danger")
        abort(403)

    return render_template(
        'reports/analytics.html',
        metrics=metrics,
        selected_project_id=project_id_arg
    )

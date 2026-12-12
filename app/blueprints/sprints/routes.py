"""
Sprint Management Blueprint Routes (Module 6)
---------------------------------------------
Implements Agile Scrum sprint lifecycle:
1. Sprint planning iterations with start date, end date, and sprint goal.
2. Status state transitions (Planned -> Active -> Completed).
3. Backlog-to-sprint task allocation.
4. Real-time velocity tracking and completion metrics.
"""

from datetime import datetime
from flask import render_template, redirect, url_for, flash, request, abort, session
from app import db
from app.models import Sprint, Task, Project
from app.blueprints.sprints import sprints_bp
from app.blueprints.auth.utils import login_required, active_project_required

VALID_SPRINT_STATUSES = ['Planned', 'Active', 'Completed']

def parse_date_safe(date_str):
    if not date_str or not date_str.strip():
        return None
    try:
        return datetime.strptime(date_str.strip(), '%Y-%m-%d').date()
    except ValueError:
        return None


@sprints_bp.route('/')
@login_required
@active_project_required
def index(project: Project):
    """
    Renders sprints overview with velocity tracking, progress bars, and sprint task lists.
    """
    sprints = project.sprints.order_by(Sprint.start_date.desc()).all()

    # Calculate overall team velocity across all Completed sprints
    completed_sprints = [s for s in sprints if s.status == 'Completed']
    total_completed_pts = sum(s.completed_points for s in completed_sprints)
    average_velocity = round(total_completed_pts / len(completed_sprints), 1) if completed_sprints else 0

    # Backlog tasks not assigned to any sprint
    unassigned_backlog = project.tasks.filter(Task.sprint_id.is_(None)).all()

    return render_template(
        'sprints/index.html',
        project=project,
        sprints=sprints,
        completed_count=len(completed_sprints),
        average_velocity=average_velocity,
        unassigned_backlog=unassigned_backlog,
        can_manage=project.can_manage_team(session.get('user_id'))
    )


@sprints_bp.route('/create', methods=['GET', 'POST'])
@login_required
@active_project_required
def create(project: Project):
    """
    Create a new sprint cycle.
    """
    if request.method == 'POST':
        sprint_name = request.form.get('sprint_name', '').strip()
        goal = request.form.get('goal', '').strip()
        start_date_str = request.form.get('start_date', '').strip()
        end_date_str = request.form.get('end_date', '').strip()
        status = request.form.get('status', 'Planned').strip()

        if not sprint_name or len(sprint_name) < 3 or len(sprint_name) > 100:
            flash("Sprint name is required (3 to 100 characters).", "warning")
            return render_template('sprints/create.html', project=project), 400

        start_date = parse_date_safe(start_date_str)
        end_date = parse_date_safe(end_date_str)

        if not start_date or not end_date:
            flash("Valid start and end dates are required for sprint planning.", "warning")
            return render_template('sprints/create.html', project=project, sprint_name=sprint_name, goal=goal), 400

        if end_date < start_date:
            flash("Sprint end date cannot be earlier than sprint start date.", "warning")
            return render_template('sprints/create.html', project=project, sprint_name=sprint_name, goal=goal), 400

        if status not in VALID_SPRINT_STATUSES:
            status = 'Planned'

        new_sprint = Sprint(
            project_id=project.id,
            sprint_name=sprint_name,
            goal=goal or None,
            start_date=start_date,
            end_date=end_date,
            status=status
        )

        try:
            db.session.add(new_sprint)
            db.session.commit()
            flash(f"Sprint '{sprint_name}' created successfully.", "success")
            return redirect(url_for('sprints.index', project_id=project.id))
        except Exception:
            db.session.rollback()
            flash("Error creating sprint.", "danger")
            return render_template('sprints/create.html', project=project), 500

    return render_template('sprints/create.html', project=project)


@sprints_bp.route('/<int:sprint_id>/edit', methods=['GET', 'POST'])
@login_required
@active_project_required
def edit(project: Project, sprint_id: int):
    """
    Edit sprint goals, dates, and status.
    """
    sprint = db.session.get(Sprint, sprint_id)
    if not sprint or sprint.project_id != project.id:
        abort(404)

    if request.method == 'POST':
        sprint_name = request.form.get('sprint_name', '').strip()
        goal = request.form.get('goal', '').strip()
        start_date_str = request.form.get('start_date', '').strip()
        end_date_str = request.form.get('end_date', '').strip()
        status = request.form.get('status', sprint.status).strip()

        if not sprint_name or len(sprint_name) < 3 or len(sprint_name) > 100:
            flash("Sprint name is required (3 to 100 characters).", "warning")
            return render_template('sprints/edit.html', project=project, sprint=sprint), 400

        start_date = parse_date_safe(start_date_str)
        end_date = parse_date_safe(end_date_str)

        if not start_date or not end_date or end_date < start_date:
            flash("Invalid sprint dates. End date must follow start date.", "warning")
            return render_template('sprints/edit.html', project=project, sprint=sprint), 400

        sprint.sprint_name = sprint_name
        sprint.goal = goal or None
        sprint.start_date = start_date
        sprint.end_date = end_date
        if status in VALID_SPRINT_STATUSES:
            sprint.status = status

        try:
            db.session.commit()
            flash(f"Sprint '{sprint.sprint_name}' updated successfully.", "success")
            return redirect(url_for('sprints.index', project_id=project.id))
        except Exception:
            db.session.rollback()
            flash("Error updating sprint.", "danger")
            return render_template('sprints/edit.html', project=project, sprint=sprint), 500

    return render_template('sprints/edit.html', project=project, sprint=sprint)


@sprints_bp.route('/<int:sprint_id>/assign-tasks', methods=['POST'])
@login_required
@active_project_required
def assign_tasks(project: Project, sprint_id: int):
    """
    Assigns selected backlog tasks to a sprint.
    """
    sprint = db.session.get(Sprint, sprint_id)
    if not sprint or sprint.project_id != project.id:
        abort(404)

    task_ids = request.form.getlist('task_ids', type=int)
    for tid in task_ids:
        task = db.session.get(Task, tid)
        if task and task.project_id == project.id:
            task.sprint_id = sprint.id
            if task.status == 'Backlog':
                task.status = 'To Do'

    try:
        db.session.commit()
        flash(f"Assigned {len(task_ids)} tasks to {sprint.sprint_name}.", "success")
    except Exception:
        db.session.rollback()
        flash("Failed to assign tasks to sprint.", "danger")

    return redirect(url_for('sprints.index', project_id=project.id))


@sprints_bp.route('/<int:sprint_id>/delete', methods=['POST'])
@login_required
@active_project_required
def delete(project: Project, sprint_id: int):
    """
    Delete sprint and release its tasks back to Backlog.
    """
    sprint = db.session.get(Sprint, sprint_id)
    if not sprint or sprint.project_id != project.id:
        abort(404)

    user_id = session.get('user_id')
    if not project.can_edit(user_id):
        flash("Access Denied: Only project leads can delete sprints.", "danger")
        abort(403)

    name = sprint.sprint_name
    try:
        # Detach tasks from sprint
        for task in sprint.tasks:
            task.sprint_id = None

        db.session.delete(sprint)
        db.session.commit()
        flash(f"Sprint '{name}' deleted. Tasks released to product backlog.", "info")
    except Exception:
        db.session.rollback()
        flash("Failed to delete sprint.", "danger")

    return redirect(url_for('sprints.index', project_id=project.id))

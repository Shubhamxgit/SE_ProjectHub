"""
Agile Kanban Task Management Blueprint Routes (Module 5)
--------------------------------------------------------
Implements the interactive Agile Kanban board:
1. Five-column workflow: Backlog, To Do, In Progress, In Review, Done.
2. Story point estimation using the Fibonacci sequence (1, 2, 3, 5, 8, 13).
3. Assignee allocation, priority levels, and sprint/requirement linkage.
4. Stage transitions with database persistence.
"""

from datetime import datetime
from flask import render_template, redirect, url_for, flash, request, abort, session, jsonify
from app import db
from app.models import Task, Requirement, Sprint, Project, ProjectMember
from app.blueprints.tasks import tasks_bp
from app.blueprints.auth.utils import login_required, active_project_required

VALID_STAGES = ['Backlog', 'To Do', 'In Progress', 'In Review', 'Done']
VALID_PRIORITIES = ['Low', 'Medium', 'High', 'Critical']
FIBONACCI_POINTS = [1, 2, 3, 5, 8, 13]

def parse_date_safe(date_str):
    if not date_str or not date_str.strip():
        return None
    try:
        return datetime.strptime(date_str.strip(), '%Y-%m-%d').date()
    except ValueError:
        return None


@tasks_bp.route('/')
@login_required
@active_project_required
def index(project: Project):
    """
    Renders the 5-column visual Kanban board.
    Groups tasks into Backlog, To Do, In Progress, In Review, and Done.
    """
    sprint_filter = request.args.get('sprint_id', type=int)

    all_tasks_query = project.tasks
    if sprint_filter:
        all_tasks_query = all_tasks_query.filter_by(sprint_id=sprint_filter)

    all_tasks = all_tasks_query.order_by(Task.id.desc()).all()

    # Partition tasks by Kanban column
    columns = {
        'Backlog': [t for t in all_tasks if t.status == 'Backlog'],
        'To Do': [t for t in all_tasks if t.status == 'To Do'],
        'In Progress': [t for t in all_tasks if t.status == 'In Progress'],
        'In Review': [t for t in all_tasks if t.status == 'In Review'],
        'Done': [t for t in all_tasks if t.status == 'Done']
    }

    sprints = project.sprints.all()
    members = project.members.all()

    return render_template(
        'tasks/kanban.html',
        project=project,
        columns=columns,
        stages=VALID_STAGES,
        sprints=sprints,
        members=members,
        selected_sprint=sprint_filter,
        can_manage=project.can_manage_team(session.get('user_id'))
    )


@tasks_bp.route('/create', methods=['GET', 'POST'])
@login_required
@active_project_required
def create(project: Project):
    """
    Creates a new Kanban task card with Fibonacci story points and requirement linkage.
    """
    members = project.members.all()
    requirements = project.requirements.all()
    sprints = project.sprints.all()

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        priority = request.form.get('priority', 'Medium').strip()
        status = request.form.get('status', 'To Do').strip()
        assigned_to_id = request.form.get('assigned_to', type=int)
        requirement_id = request.form.get('requirement_id', type=int)
        sprint_id = request.form.get('sprint_id', type=int)
        deadline_str = request.form.get('deadline', '').strip()
        story_points = request.form.get('story_points', type=int) or 1

        if not title or len(title) < 3 or len(title) > 150:
            flash("Task title must be between 3 and 150 characters.", "warning")
            return render_template('tasks/create.html', project=project, members=members, requirements=requirements, sprints=sprints, title=title, description=description), 400

        if priority not in VALID_PRIORITIES:
            priority = 'Medium'
        if status not in VALID_STAGES:
            status = 'To Do'
        if story_points not in FIBONACCI_POINTS:
            story_points = 1

        deadline = parse_date_safe(deadline_str)

        # Auto-generate TSK-XXX code
        count = project.tasks.count() + 1
        task_code = f"TSK-{count:03d}"
        while project.tasks.filter_by(task_code=task_code).first():
            count += 1
            task_code = f"TSK-{count:03d}"

        new_task = Task(
            task_code=task_code,
            project_id=project.id,
            sprint_id=sprint_id if sprint_id else None,
            requirement_id=requirement_id if requirement_id else None,
            title=title,
            description=description or None,
            assigned_to=assigned_to_id if assigned_to_id else None,
            priority=priority,
            story_points=story_points,
            status=status,
            deadline=deadline
        )

        try:
            db.session.add(new_task)
            db.session.commit()
            flash(f"Task '{task_code}: {title}' added to Kanban board.", "success")
            return redirect(url_for('tasks.index', project_id=project.id))
        except Exception:
            db.session.rollback()
            flash("Error creating task. Please try again.", "danger")
            return render_template('tasks/create.html', project=project, members=members, requirements=requirements, sprints=sprints), 500

    return render_template('tasks/create.html', project=project, members=members, requirements=requirements, sprints=sprints)


@tasks_bp.route('/<int:task_id>/move', methods=['POST'])
@login_required
@active_project_required
def move(project: Project, task_id: int):
    """
    Moves a task card to another Kanban column stage and persists in SQLite.
    Supports both standard form submission and AJAX/JSON requests.
    """
    task = db.session.get(Task, task_id)
    if not task or task.project_id != project.id:
        abort(404)

    new_stage = request.form.get('status') or (request.get_json() or {}).get('status')
    if new_stage not in VALID_STAGES:
        flash("Invalid Kanban workflow stage.", "warning")
        return redirect(url_for('tasks.index', project_id=project.id))

    old_stage = task.status
    task.status = new_stage

    try:
        db.session.commit()
        if request.is_json:
            return jsonify({'success': True, 'task_code': task.task_code, 'new_status': task.status})
        flash(f"Moved {task.task_code} from '{old_stage}' to '{new_stage}'.", "success")
    except Exception:
        db.session.rollback()
        if request.is_json:
            return jsonify({'success': False, 'error': 'Database commit failed'}), 500
        flash("Failed to update task stage.", "danger")

    return redirect(url_for('tasks.index', project_id=project.id))


@tasks_bp.route('/<int:task_id>/edit', methods=['GET', 'POST'])
@login_required
@active_project_required
def edit(project: Project, task_id: int):
    """
    Edit task details.
    """
    task = db.session.get(Task, task_id)
    if not task or task.project_id != project.id:
        abort(404)

    members = project.members.all()
    requirements = project.requirements.all()
    sprints = project.sprints.all()

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        priority = request.form.get('priority', task.priority).strip()
        status = request.form.get('status', task.status).strip()
        assigned_to_id = request.form.get('assigned_to', type=int)
        requirement_id = request.form.get('requirement_id', type=int)
        sprint_id = request.form.get('sprint_id', type=int)
        deadline_str = request.form.get('deadline', '').strip()
        story_points = request.form.get('story_points', type=int) or task.story_points

        if not title or len(title) < 3 or len(title) > 150:
            flash("Task title must be between 3 and 150 characters.", "warning")
            return render_template('tasks/edit.html', project=project, task=task, members=members, requirements=requirements, sprints=sprints), 400

        task.title = title
        task.description = description or None
        if priority in VALID_PRIORITIES:
            task.priority = priority
        if status in VALID_STAGES:
            task.status = status
        if story_points in FIBONACCI_POINTS:
            task.story_points = story_points

        task.assigned_to = assigned_to_id if assigned_to_id else None
        task.requirement_id = requirement_id if requirement_id else None
        task.sprint_id = sprint_id if sprint_id else None
        task.deadline = parse_date_safe(deadline_str)

        try:
            db.session.commit()
            flash(f"Task '{task.task_code}' updated successfully.", "success")
            return redirect(url_for('tasks.index', project_id=project.id))
        except Exception:
            db.session.rollback()
            flash("Error updating task.", "danger")
            return render_template('tasks/edit.html', project=project, task=task, members=members, requirements=requirements, sprints=sprints), 500

    return render_template('tasks/edit.html', project=project, task=task, members=members, requirements=requirements, sprints=sprints)


@tasks_bp.route('/<int:task_id>/delete', methods=['POST'])
@login_required
@active_project_required
def delete(project: Project, task_id: int):
    """
    Delete task card.
    """
    task = db.session.get(Task, task_id)
    if not task or task.project_id != project.id:
        abort(404)

    code = task.task_code
    try:
        db.session.delete(task)
        db.session.commit()
        flash(f"Task '{code}' deleted from Kanban board.", "info")
    except Exception:
        db.session.rollback()
        flash("Failed to delete task.", "danger")

    return redirect(url_for('tasks.index', project_id=project.id))

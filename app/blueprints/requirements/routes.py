"""
Requirements Management Blueprint Routes (Module 4)
---------------------------------------------------
Handles software requirements engineering adhering to academic SE syllabus:
1. Requirements cataloging with automated codes (REQ-001, REQ-002).
2. Category classification (Functional, Non-Functional, Constraint).
3. MoSCoW Prioritization (Must Have, Should Have, Could Have, Won't Have).
4. Requirement lifecycle status tracking (Draft, Approved, In Progress, Implemented, Verified).
5. Linkage to development tasks and test cases for traceability.
"""

from flask import render_template, redirect, url_for, flash, request, abort, session
from app import db
from app.models import Requirement, Project
from app.blueprints.requirements import requirements_bp
from app.blueprints.auth.utils import login_required, active_project_required

VALID_CATEGORIES = ['Functional', 'Non-Functional', 'Constraint']
VALID_PRIORITIES = ['Must Have', 'Should Have', 'Could Have', "Won't Have"]
VALID_STATUSES = ['Draft', 'Approved', 'In Progress', 'Implemented', 'Verified']


@requirements_bp.route('/')
@login_required
@active_project_required
def index(project: Project):
    """
    Renders the requirements catalog for the active project.
    Supports filtering by priority (MoSCoW) and category.
    """
    category_filter = request.args.get('category', '').strip()
    priority_filter = request.args.get('priority', '').strip()

    query = project.requirements

    if category_filter and category_filter in VALID_CATEGORIES:
        query = query.filter_by(category=category_filter)
    if priority_filter and priority_filter in VALID_PRIORITIES:
        query = query.filter_by(priority=priority_filter)

    requirements = query.order_by(Requirement.id.asc()).all()

    # Calculate MoSCoW distribution metrics
    must_count = project.requirements.filter_by(priority='Must Have').count()
    should_count = project.requirements.filter_by(priority='Should Have').count()
    could_count = project.requirements.filter_by(priority='Could Have').count()
    wont_count = project.requirements.filter_by(priority="Won't Have").count()

    return render_template(
        'requirements/index.html',
        project=project,
        requirements=requirements,
        category_filter=category_filter,
        priority_filter=priority_filter,
        must_count=must_count,
        should_count=should_count,
        could_count=could_count,
        wont_count=wont_count,
        can_manage=project.can_manage_team(session.get('user_id'))
    )


@requirements_bp.route('/create', methods=['GET', 'POST'])
@login_required
@active_project_required
def create(project: Project):
    """
    Create a new requirement with auto-generated REQ-XXX code.
    """
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        category = request.form.get('category', 'Functional').strip()
        priority = request.form.get('priority', 'Must Have').strip()
        status = request.form.get('status', 'Draft').strip()

        if not title or len(title) < 3 or len(title) > 150:
            flash("Requirement title is required (3 to 150 characters).", "warning")
            return render_template('requirements/create.html', project=project, title=title, description=description, category=category, priority=priority, status=status), 400

        if not description:
            flash("Please provide a detailed specification or acceptance criteria for this requirement.", "warning")
            return render_template('requirements/create.html', project=project, title=title, description=description, category=category, priority=priority, status=status), 400

        if category not in VALID_CATEGORIES:
            category = 'Functional'
        if priority not in VALID_PRIORITIES:
            priority = 'Must Have'
        if status not in VALID_STATUSES:
            status = 'Draft'

        # Auto-generate REQ-XXX code
        count = project.requirements.count() + 1
        req_code = f"REQ-{count:03d}"

        # Ensure uniqueness within project
        while project.requirements.filter_by(req_code=req_code).first():
            count += 1
            req_code = f"REQ-{count:03d}"

        new_req = Requirement(
            req_code=req_code,
            project_id=project.id,
            title=title,
            description=description,
            category=category,
            priority=priority,
            status=status
        )

        try:
            db.session.add(new_req)
            db.session.commit()
            flash(f"Requirement '{req_code}: {title}' cataloged successfully.", "success")
            return redirect(url_for('requirements.index', project_id=project.id))
        except Exception:
            db.session.rollback()
            flash("Database error while creating requirement.", "danger")
            return render_template('requirements/create.html', project=project), 500

    return render_template('requirements/create.html', project=project)


@requirements_bp.route('/<int:req_id>/edit', methods=['GET', 'POST'])
@login_required
@active_project_required
def edit(project: Project, req_id: int):
    """
    Edit existing requirement specifications.
    """
    req = db.session.get(Requirement, req_id)
    if not req or req.project_id != project.id:
        abort(404)

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        category = request.form.get('category', req.category).strip()
        priority = request.form.get('priority', req.priority).strip()
        status = request.form.get('status', req.status).strip()

        if not title or len(title) < 3 or len(title) > 150:
            flash("Requirement title is required (3 to 150 characters).", "warning")
            return render_template('requirements/edit.html', project=project, req=req), 400

        if not description:
            flash("Requirement description cannot be empty.", "warning")
            return render_template('requirements/edit.html', project=project, req=req), 400

        if category in VALID_CATEGORIES:
            req.category = category
        if priority in VALID_PRIORITIES:
            req.priority = priority
        if status in VALID_STATUSES:
            req.status = status

        req.title = title
        req.description = description

        try:
            db.session.commit()
            flash(f"Requirement '{req.req_code}' updated successfully.", "success")
            return redirect(url_for('requirements.index', project_id=project.id))
        except Exception:
            db.session.rollback()
            flash("Error saving requirement changes.", "danger")
            return render_template('requirements/edit.html', project=project, req=req), 500

    return render_template('requirements/edit.html', project=project, req=req)


@requirements_bp.route('/<int:req_id>/delete', methods=['POST'])
@login_required
@active_project_required
def delete(project: Project, req_id: int):
    """
    Delete requirement.
    """
    req = db.session.get(Requirement, req_id)
    if not req or req.project_id != project.id:
        abort(404)

    user_id = session.get('user_id')
    if not project.can_edit(user_id):
        flash("Access Denied: Only project leads can delete requirements.", "danger")
        abort(403)

    code = req.req_code
    try:
        db.session.delete(req)
        db.session.commit()
        flash(f"Requirement '{code}' deleted.", "info")
    except Exception:
        db.session.rollback()
        flash("Failed to delete requirement.", "danger")

    return redirect(url_for('requirements.index', project_id=project.id))

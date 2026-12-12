"""
SE ProjectHub - Security, RBAC & Authorization Utilities
---------------------------------------------------------
This module provides security decorators and helpers for:
1. User session verification (@login_required)
2. Role-Based Access Control (@role_required)
3. Project ownership and authorization validation (@project_access_required)
4. Password hashing via Werkzeug security (hash_password, verify_password)

Software Engineering Principle: Defense-in-depth, least privilege, and server-side validation.
"""

from functools import wraps
from flask import session, redirect, url_for, flash, abort, request
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from app.models import User, Project, ProjectMember

def hash_password(password: str) -> str:
    """
    Hashes a plain-text password using Werkzeug's secure Scrypt algorithm.
    """
    return generate_password_hash(password, method='scrypt')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verifies a plain-text password against a stored cryptographic hash.
    """
    return check_password_hash(hashed_password, plain_password)

def login_required(f):
    """
    Decorator to protect routes from unauthenticated access.
    Validates both session existence and active database record.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = session.get('user_id')
        if not user_id:
            flash("Please sign in to access this project resource.", "warning")
            return redirect(url_for('auth.login', next=request.url))

        # Defense-in-depth: Verify user still exists in database
        user = db.session.get(User, user_id)
        if not user:
            session.clear()
            flash("Session expired or user account not found. Please sign in again.", "warning")
            return redirect(url_for('auth.login'))

        return f(*args, **kwargs)
    return decorated_function

def role_required(*allowed_roles):
    """
    Decorator for Role-Based Access Control (RBAC).
    Verifies user role directly from database to prevent stale session exploitation.
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            user_id = session.get('user_id')
            if not user_id:
                flash("Please sign in to proceed.", "warning")
                return redirect(url_for('auth.login', next=request.url))

            user = db.session.get(User, user_id)
            if not user:
                session.clear()
                flash("User session invalid. Please sign in again.", "warning")
                return redirect(url_for('auth.login'))

            if user.role not in allowed_roles:
                flash(f"Access Denied: Action restricted to {', '.join(allowed_roles)} roles.", "danger")
                abort(403)

            return f(*args, **kwargs)
        return decorated_function
    return decorator

def check_project_access(project_id: int, user_id: int | None = None) -> bool:
    """
    Verifies that the user owns or is an assigned member of the given project.
    Prevents unauthorized cross-project data leakage.
    """
    if user_id is None:
        user_id = session.get('user_id')

    if not user_id:
        return False

    try:
        project_id = int(project_id)
        if project_id <= 0:
            return False
    except (ValueError, TypeError):
        return False

    project = db.session.get(Project, project_id)
    if not project:
        return False

    return project.is_member(user_id)

def project_access_required(f):
    """
    Route decorator for endpoints taking 'project_id' as a URL parameter.
    Guarantees that project ownership and membership authorization cannot be bypassed:
    1. Authenticates active session and database user.
    2. Validates positive integer project ID.
    3. Confirms project existence (returns 404 if not found).
    4. Confirms membership or ownership (returns 403 if unauthorized).
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = session.get('user_id')
        if not user_id:
            flash("Please sign in to view this project.", "warning")
            return redirect(url_for('auth.login', next=request.url))

        user = db.session.get(User, user_id)
        if not user:
            session.clear()
            flash("User session invalid. Please sign in again.", "warning")
            return redirect(url_for('auth.login'))

        raw_project_id = kwargs.get('project_id')
        try:
            project_id = int(raw_project_id)
            if project_id <= 0:
                abort(404)
        except (ValueError, TypeError):
            abort(404)

        project = db.session.get(Project, project_id)
        if not project:
            abort(404)

        if not project.is_member(user.id):
            flash("Access Denied: You are not an assigned team member of this project.", "danger")
            abort(403)

        return f(*args, **kwargs)
    return decorated_function

def get_active_project():
    """
    Retrieves the active project for the current logged-in user.
    Checks URL query param ?project_id=... or session['active_project_id'],
    falling back to the user's latest project.
    """
    user_id = session.get('user_id')
    if not user_id:
        return None

    raw_pid = request.args.get('project_id', type=int) or session.get('active_project_id')
    if raw_pid:
        proj = db.session.get(Project, raw_pid)
        if proj and proj.is_member(user_id):
            session['active_project_id'] = proj.id
            session['active_project_title'] = proj.title
            return proj

    # Fallback to the user's most recent project
    from sqlalchemy import or_
    latest = Project.query.filter(
        or_(
            Project.created_by == user_id,
            Project.members.any(ProjectMember.user_id == user_id)
        )
    ).order_by(Project.created_at.desc()).first()

    if latest:
        session['active_project_id'] = latest.id
        session['active_project_title'] = latest.title
        return latest

    return None

def active_project_required(f):
    """
    Decorator for views in SDLC modules (Requirements, Tasks, Sprints, Risks, QA).
    Ensures the user has an active, accessible project selected.
    Injects 'project' into kwargs.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please sign in to proceed.", "warning")
            return redirect(url_for('auth.login', next=request.url))

        project = get_active_project()
        if not project:
            flash("Please select or initialize an active project first to manage this module.", "info")
            return redirect(url_for('projects.index'))

        kwargs['project'] = project
        return f(*args, **kwargs)
    return decorated_function

"""
Project Management & Team Allocation Blueprint Routes (Step 3)
--------------------------------------------------------------
Handles:
1. Project Creation, Overview, Editing, and Deletion.
2. User's Personal Project Portfolio Roster.
3. Detailed Project Workspace with SDLC module navigation.
4. Student Email Lookup and Team Member Allocation.
5. Project-Specific Role Assignment (Team Lead, Developer, Tester, Faculty Guide).
6. Authorization checks ensuring only authorized leads can manage teams or edit projects,
   and only owners can delete projects.
"""

from datetime import datetime
from flask import render_template, redirect, url_for, flash, request, session, abort, jsonify
from sqlalchemy import or_
from app import db
from app.models import User, Project, ProjectMember
from app.blueprints.projects import projects_bp
from app.blueprints.auth.utils import login_required, role_required, project_access_required

# Allowed project domain categories for academic consistency
VALID_STATUSES = ['Planning', 'In Progress', 'Under Review', 'Completed']
VALID_PROJECT_ROLES = ['Team Lead', 'Developer', 'Tester', 'Faculty Guide']

def parse_date_safe(date_str):
    """Parses YYYY-MM-DD date string or returns None."""
    if not date_str or not date_str.strip():
        return None
    try:
        return datetime.strptime(date_str.strip(), '%Y-%m-%d').date()
    except ValueError:
        return None


@projects_bp.route('/')
@login_required
def index():
    """
    Lists all projects that the logged-in user owns or is an assigned member of.
    """
    user_id = session.get('user_id')

    # Query projects where user is creator OR has a ProjectMember record
    user_projects = Project.query.filter(
        or_(
            Project.created_by == user_id,
            Project.members.any(ProjectMember.user_id == user_id)
        )
    ).order_by(Project.created_at.desc()).all()

    return render_template('projects/index.html', projects=user_projects)


@projects_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """
    Project creation endpoint with input validation and automated owner membership assignment.
    """
    user_id = session.get('user_id')

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        domain = request.form.get('domain', '').strip()
        description = request.form.get('description', '').strip()
        objectives = request.form.get('objectives', '').strip()
        repo_url = request.form.get('repo_url', '').strip()
        status = request.form.get('status', 'Planning').strip()
        start_date_str = request.form.get('start_date', '').strip()
        end_date_str = request.form.get('end_date', '').strip()

        # Validation 1: Required Title & Domain
        if not title or len(title) < 3 or len(title) > 150:
            flash("Project title is required and must be between 3 and 150 characters.", "warning")
            return render_template('projects/create.html', title=title, domain=domain, description=description, objectives=objectives, repo_url=repo_url, status=status), 400

        if not domain or len(domain) < 2 or len(domain) > 50:
            flash("Academic domain category is required (e.g. Web Development, AI/ML, Cloud).", "warning")
            return render_template('projects/create.html', title=title, domain=domain, description=description, objectives=objectives, repo_url=repo_url, status=status), 400

        # Validation 2: Status
        if status not in VALID_STATUSES:
            status = 'Planning'

        # Validation 3: Date parsing and logical sequence
        start_date = parse_date_safe(start_date_str)
        end_date = parse_date_safe(end_date_str)

        if start_date_str and not start_date:
            flash("Invalid start date format. Please use YYYY-MM-DD.", "warning")
            return render_template('projects/create.html', title=title, domain=domain, description=description, objectives=objectives, repo_url=repo_url, status=status), 400

        if end_date_str and not end_date:
            flash("Invalid end date format. Please use YYYY-MM-DD.", "warning")
            return render_template('projects/create.html', title=title, domain=domain, description=description, objectives=objectives, repo_url=repo_url, status=status), 400

        if start_date and end_date and end_date < start_date:
            flash("Target submission/end date cannot be earlier than project start date.", "warning")
            return render_template('projects/create.html', title=title, domain=domain, description=description, objectives=objectives, repo_url=repo_url, status=status), 400

        # Create Project
        new_project = Project(
            title=title,
            domain=domain,
            description=description or None,
            objectives=objectives or None,
            repo_url=repo_url or None,
            status=status,
            start_date=start_date,
            end_date=end_date,
            created_by=user_id
        )

        try:
            db.session.add(new_project)
            db.session.flush()  # Flush to generate new_project.id

            # Automatically assign creator as Team Lead in project_members
            owner_member = ProjectMember(
                project_id=new_project.id,
                user_id=user_id,
                project_role='Team Lead'
            )
            db.session.add(owner_member)
            db.session.commit()

            # Set as active project in session
            session['active_project_id'] = new_project.id
            session['active_project_title'] = new_project.title

            flash(f"Project '{new_project.title}' initialized successfully!", "success")
            return redirect(url_for('projects.detail', project_id=new_project.id))
        except Exception:
            db.session.rollback()
            flash("An error occurred while creating the project. Please try again.", "danger")
            return render_template('projects/create.html', title=title, domain=domain, description=description, objectives=objectives, repo_url=repo_url, status=status), 500

    return render_template('projects/create.html')


@projects_bp.route('/<int:project_id>')
@login_required
@project_access_required
def detail(project_id: int):
    """
    Project workspace overview showing project metadata, team roster preview,
    and access points to SDLC modules.
    """
    project = db.session.get(Project, project_id)
    if not project:
        abort(404)

    user_id = session.get('user_id')
    # Save as active working project in session
    session['active_project_id'] = project.id
    session['active_project_title'] = project.title

    members = project.members.all()
    user_project_role = project.get_member_role(user_id)

    return render_template(
        'projects/detail.html',
        project=project,
        members=members,
        user_project_role=user_project_role,
        can_manage_team=project.can_manage_team(user_id),
        can_edit=project.can_edit(user_id),
        can_delete=project.can_delete(user_id)
    )


@projects_bp.route('/<int:project_id>/edit', methods=['GET', 'POST'])
@login_required
@project_access_required
def edit(project_id: int):
    """
    Edit project details.
    Authorization Rule: Only the project owner or designated Team Leads can edit metadata.
    """
    project = db.session.get(Project, project_id)
    if not project:
        abort(404)

    user_id = session.get('user_id')
    if not project.can_edit(user_id):
        flash("Access Denied: Only project owners and team leads can edit project details.", "danger")
        abort(403)

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        domain = request.form.get('domain', '').strip()
        description = request.form.get('description', '').strip()
        objectives = request.form.get('objectives', '').strip()
        repo_url = request.form.get('repo_url', '').strip()
        status = request.form.get('status', project.status).strip()
        start_date_str = request.form.get('start_date', '').strip()
        end_date_str = request.form.get('end_date', '').strip()

        if not title or len(title) < 3 or len(title) > 150:
            flash("Project title must be between 3 and 150 characters.", "warning")
            return render_template('projects/edit.html', project=project), 400

        if not domain or len(domain) < 2 or len(domain) > 50:
            flash("Domain category must be between 2 and 50 characters.", "warning")
            return render_template('projects/edit.html', project=project), 400

        if status not in VALID_STATUSES:
            status = project.status

        start_date = parse_date_safe(start_date_str)
        end_date = parse_date_safe(end_date_str)

        if start_date and end_date and end_date < start_date:
            flash("Target submission/end date cannot be earlier than project start date.", "warning")
            return render_template('projects/edit.html', project=project), 400

        project.title = title
        project.domain = domain
        project.description = description or None
        project.objectives = objectives or None
        project.repo_url = repo_url or None
        project.status = status
        project.start_date = start_date
        project.end_date = end_date

        try:
            db.session.commit()
            session['active_project_title'] = project.title
            flash("Project specifications updated successfully.", "success")
            return redirect(url_for('projects.detail', project_id=project.id))
        except Exception:
            db.session.rollback()
            flash("Error updating project details. Please try again.", "danger")
            return render_template('projects/edit.html', project=project), 500

    return render_template('projects/edit.html', project=project)


@projects_bp.route('/<int:project_id>/delete', methods=['POST'])
@login_required
@project_access_required
def delete(project_id: int):
    """
    Delete a project and its team allocations.
    Authorization Rule: Strictly restricted to the Project Creator / Owner.
    """
    project = db.session.get(Project, project_id)
    if not project:
        abort(404)

    user_id = session.get('user_id')
    if not project.can_delete(user_id):
        flash("Access Denied: Only the original project creator/owner can delete this project.", "danger")
        abort(403)

    project_title = project.title

    try:
        db.session.delete(project)
        db.session.commit()

        if session.get('active_project_id') == project_id:
            session.pop('active_project_id', None)
            session.pop('active_project_title', None)

        flash(f"Project '{project_title}' and its team allocations have been deleted.", "info")
        return redirect(url_for('projects.index'))
    except Exception:
        db.session.rollback()
        flash("Error occurred while deleting the project.", "danger")
        return redirect(url_for('projects.detail', project_id=project_id))


@projects_bp.route('/<int:project_id>/team')
@login_required
@project_access_required
def team(project_id: int):
    """
    Dedicated Team Management Workspace.
    Shows the complete member roster with project roles and an invitation form for leads.
    """
    project = db.session.get(Project, project_id)
    if not project:
        abort(404)

    user_id = session.get('user_id')
    members = project.members.all()

    return render_template(
        'projects/team.html',
        project=project,
        members=members,
        user_project_role=project.get_member_role(user_id),
        can_manage_team=project.can_manage_team(user_id),
        valid_roles=VALID_PROJECT_ROLES
    )


@projects_bp.route('/<int:project_id>/team/add', methods=['POST'])
@login_required
@project_access_required
def team_add(project_id: int):
    """
    Add a registered user to the project team with a specific role.
    Authorization: Project Owner and Team Leads only.
    """
    project = db.session.get(Project, project_id)
    if not project:
        abort(404)

    user_id = session.get('user_id')
    if not project.can_manage_team(user_id):
        flash("Access Denied: Only project owners and team leads can add team members.", "danger")
        abort(403)

    email = request.form.get('email', '').strip().lower()
    project_role = request.form.get('project_role', 'Developer').strip()

    if not email:
        flash("Please provide the registered email address of the team member.", "warning")
        return redirect(url_for('projects.team', project_id=project.id))

    if project_role not in VALID_PROJECT_ROLES:
        project_role = 'Developer'

    # Search for user in database
    target_user = User.query.filter_by(email=email).first()
    if not target_user:
        flash(f"No registered student or faculty found with email '{email}'. Please ensure they register first.", "warning")
        return redirect(url_for('projects.team', project_id=project.id))

    # Duplicate membership prevention
    if project.is_member(target_user.id):
        flash(f"'{target_user.full_name}' ({email}) is already an assigned member of this project.", "info")
        return redirect(url_for('projects.team', project_id=project.id))

    new_member = ProjectMember(
        project_id=project.id,
        user_id=target_user.id,
        project_role=project_role
    )

    try:
        db.session.add(new_member)
        db.session.commit()
        flash(f"Added {target_user.full_name} ({target_user.email}) as {project_role}.", "success")
    except Exception:
        db.session.rollback()
        flash("An error occurred while adding the team member.", "danger")

    return redirect(url_for('projects.team', project_id=project.id))


@projects_bp.route('/<int:project_id>/team/remove/<int:member_id>', methods=['POST'])
@login_required
@project_access_required
def team_remove(project_id: int, member_id: int):
    """
    Remove a team member from the project.
    Authorization: Project Owner and Team Leads only.
    Safety: Project Owner cannot be removed from their own project.
    """
    project = db.session.get(Project, project_id)
    if not project:
        abort(404)

    user_id = session.get('user_id')
    if not project.can_manage_team(user_id):
        flash("Access Denied: Only project owners and team leads can remove team members.", "danger")
        abort(403)

    member = db.session.get(ProjectMember, member_id)
    if not member or member.project_id != project.id:
        abort(404)

    # Protect project owner
    if member.user_id == project.created_by:
        flash("Safety Rule: The original project creator/owner cannot be removed from the team.", "warning")
        return redirect(url_for('projects.team', project_id=project.id))

    member_name = member.user.full_name if member.user else "Member"

    try:
        db.session.delete(member)
        db.session.commit()
        flash(f"Removed {member_name} from the project team.", "info")
    except Exception:
        db.session.rollback()
        flash("Failed to remove team member.", "danger")

    return redirect(url_for('projects.team', project_id=project.id))


@projects_bp.route('/search-students')
@login_required
def search_students():
    """
    JSON search endpoint for querying registered students and faculty by email substring.
    """
    query = request.args.get('q', '').strip().lower()
    if not query or len(query) < 2:
        return jsonify([])

    results = User.query.filter(User.email.ilike(f"%{query}%")).limit(10).all()
    users_data = [
        {
            'id': u.id,
            'full_name': u.full_name,
            'email': u.email,
            'role': u.role
        }
        for u in results
    ]
    return jsonify(users_data)


@projects_bp.route('/faculty/evaluation')
@login_required
@role_required('faculty')
def faculty_portal():
    """
    Protected faculty-only route.
    Demonstrates Role-Based Access Control (RBAC):
    Only users with role == 'faculty' can access this endpoint.
    """
    return render_template(
        'shared/module_placeholder.html',
        module_name="Faculty Evaluation & Oversight Portal",
        module_code="FAC-01",
        step_number="Step 5",
        description="Faculty portal to inspect student project progress, review RTM, and assign viva scores.",
        features=[
            "Cross-project evaluation roster",
            "Individual contribution metrics",
            "Viva voce defense rubric grading"
        ]
    )

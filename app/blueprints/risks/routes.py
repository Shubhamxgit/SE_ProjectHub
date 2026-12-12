"""
Risk Management Blueprint Routes (Module 7)
-------------------------------------------
Implements the formal Software Engineering Risk Exposure Matrix:
1. Automated mathematical Risk Score calculation: Score = Probability (1-5) x Impact (1-5).
2. Four-tier severity categorization: Low (1-6), Medium (8-12), High (15-19), Critical (20-25).
3. Risk mitigation (prevention) and contingency (fallback) strategy documentation.
4. Risk custodian assignment and resolution lifecycle (Identified, Open, Mitigated, Closed).
"""

from flask import render_template, redirect, url_for, flash, request, abort, session
from app import db
from app.models import Risk, Project
from app.blueprints.risks import risks_bp
from app.blueprints.auth.utils import login_required, active_project_required

VALID_CATEGORIES = ['Technical', 'Schedule', 'Resource', 'Operational']
VALID_STATUSES = ['Identified', 'Open', 'Mitigated', 'Closed']


@risks_bp.route('/')
@login_required
@active_project_required
def index(project: Project):
    """
    Renders the risk exposure matrix register and summary heat distribution.
    """
    status_filter = request.args.get('status', '').strip()
    query = project.risks

    if status_filter and status_filter in VALID_STATUSES:
        query = query.filter_by(status=status_filter)

    risks = query.order_by(Risk.risk_score.desc()).all()

    # Risk level counts
    critical_count = sum(1 for r in project.risks.all() if r.level == 'Critical' and r.status != 'Closed')
    high_count = sum(1 for r in project.risks.all() if r.level == 'High' and r.status != 'Closed')
    medium_count = sum(1 for r in project.risks.all() if r.level == 'Medium' and r.status != 'Closed')
    low_count = sum(1 for r in project.risks.all() if r.level == 'Low' and r.status != 'Closed')

    members = project.members.all()

    return render_template(
        'risks/index.html',
        project=project,
        risks=risks,
        status_filter=status_filter,
        critical_count=critical_count,
        high_count=high_count,
        medium_count=medium_count,
        low_count=low_count,
        members=members,
        can_manage=project.can_manage_team(session.get('user_id'))
    )


@risks_bp.route('/create', methods=['GET', 'POST'])
@login_required
@active_project_required
def create(project: Project):
    """
    Creates a new project risk with automated score calculation.
    """
    members = project.members.all()

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        category = request.form.get('category', 'Technical').strip()
        probability = request.form.get('probability', type=int) or 3
        impact = request.form.get('impact', type=int) or 3
        mitigation = request.form.get('mitigation', '').strip()
        contingency = request.form.get('contingency', '').strip()
        owner_id = request.form.get('owner_id', type=int)
        status = request.form.get('status', 'Identified').strip()

        if not title or len(title) < 3 or len(title) > 150:
            flash("Risk title must be between 3 and 150 characters.", "warning")
            return render_template('risks/create.html', project=project, members=members), 400

        if not description or not mitigation:
            flash("Please provide both a description of the risk hazard and a concrete mitigation strategy.", "warning")
            return render_template('risks/create.html', project=project, members=members), 400

        # Enforce 1-5 scale
        probability = max(1, min(5, probability))
        impact = max(1, min(5, impact))
        risk_score = probability * impact

        if category not in VALID_CATEGORIES:
            category = 'Technical'
        if status not in VALID_STATUSES:
            status = 'Identified'

        # Auto-generate RSK-XXX code
        count = project.risks.count() + 1
        risk_code = f"RSK-{count:03d}"
        while project.risks.filter_by(risk_code=risk_code).first():
            count += 1
            risk_code = f"RSK-{count:03d}"

        new_risk = Risk(
            risk_code=risk_code,
            project_id=project.id,
            title=title,
            description=description,
            category=category,
            probability=probability,
            impact=impact,
            risk_score=risk_score,
            mitigation=mitigation,
            contingency=contingency or None,
            owner_id=owner_id if owner_id else None,
            status=status
        )

        try:
            db.session.add(new_risk)
            db.session.commit()
            flash(f"Risk '{risk_code}: {title}' logged (Exposure Score: {risk_score} - {new_risk.level}).", "success")
            return redirect(url_for('risks.index', project_id=project.id))
        except Exception:
            db.session.rollback()
            flash("Error logging risk.", "danger")
            return render_template('risks/create.html', project=project, members=members), 500

    return render_template('risks/create.html', project=project, members=members)


@risks_bp.route('/<int:risk_id>/edit', methods=['GET', 'POST'])
@login_required
@active_project_required
def edit(project: Project, risk_id: int):
    """
    Edit risk attributes, probabilities, and mitigation plans.
    """
    risk = db.session.get(Risk, risk_id)
    if not risk or risk.project_id != project.id:
        abort(404)

    members = project.members.all()

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        category = request.form.get('category', risk.category).strip()
        probability = request.form.get('probability', type=int) or risk.probability
        impact = request.form.get('impact', type=int) or risk.impact
        mitigation = request.form.get('mitigation', '').strip()
        contingency = request.form.get('contingency', '').strip()
        owner_id = request.form.get('owner_id', type=int)
        status = request.form.get('status', risk.status).strip()

        if not title or len(title) < 3 or len(title) > 150:
            flash("Risk title must be between 3 and 150 characters.", "warning")
            return render_template('risks/edit.html', project=project, risk=risk, members=members), 400

        if not description or not mitigation:
            flash("Description and mitigation plan are required.", "warning")
            return render_template('risks/edit.html', project=project, risk=risk, members=members), 400

        probability = max(1, min(5, probability))
        impact = max(1, min(5, impact))

        risk.title = title
        risk.description = description
        if category in VALID_CATEGORIES:
            risk.category = category
        risk.probability = probability
        risk.impact = impact
        risk.risk_score = probability * impact
        risk.mitigation = mitigation
        risk.contingency = contingency or None
        risk.owner_id = owner_id if owner_id else None
        if status in VALID_STATUSES:
            risk.status = status

        try:
            db.session.commit()
            flash(f"Risk '{risk.risk_code}' updated successfully (Score: {risk.risk_score} - {risk.level}).", "success")
            return redirect(url_for('risks.index', project_id=project.id))
        except Exception:
            db.session.rollback()
            flash("Error updating risk record.", "danger")
            return render_template('risks/edit.html', project=project, risk=risk, members=members), 500

    return render_template('risks/edit.html', project=project, risk=risk, members=members)


@risks_bp.route('/<int:risk_id>/delete', methods=['POST'])
@login_required
@active_project_required
def delete(project: Project, risk_id: int):
    """
    Delete risk record.
    """
    risk = db.session.get(Risk, risk_id)
    if not risk or risk.project_id != project.id:
        abort(404)

    user_id = session.get('user_id')
    if not project.can_edit(user_id):
        flash("Access Denied: Only project leads can delete risk records.", "danger")
        abort(403)

    code = risk.risk_code
    try:
        db.session.delete(risk)
        db.session.commit()
        flash(f"Risk '{code}' deleted from register.", "info")
    except Exception:
        db.session.rollback()
        flash("Failed to delete risk.", "danger")

    return redirect(url_for('risks.index', project_id=project.id))

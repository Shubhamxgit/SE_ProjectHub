"""
Authentication Blueprint Routes (Step 2 - Security Hardened)
-----------------------------------------------------------
Handles:
1. Student Registration (Public registration strictly restricted to students).
2. Administrator-Controlled Faculty Account Provisioning (/admin/create-faculty).
3. User Login with Scrypt password verification, session fixation prevention, and redirect hardening.
4. User Logout with session clearance.
5. Minimum 8-character password enforcement.
"""

import re
from flask import render_template, redirect, url_for, flash, request, session
from app import db
from app.models import User
from app.blueprints.auth import auth_bp
from app.blueprints.auth.utils import login_required, role_required

# RFC 5322 compliant simplified email regex
EMAIL_REGEX = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """
    Public student registration endpoint.
    Security Constraint: Public registration is strictly restricted to Student accounts.
    Faculty and Administrator accounts cannot be self-registered publicly.
    """
    if 'user_id' in session:
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        submitted_role = request.form.get('role', 'student').strip().lower()

        # Security Check 1: Enforce Student-only public registration
        if submitted_role != 'student':
            flash("Unauthorized: Public registration is restricted to Student accounts. Faculty accounts must be provisioned by an administrator.", "danger")
            return render_template('auth/register.html', full_name=full_name, email=email), 403

        # Validation 2: Required fields
        if not full_name or not email or not password or not confirm_password:
            flash("All fields are required. Please fill in the complete registration form.", "warning")
            return render_template('auth/register.html', full_name=full_name, email=email), 400

        # Validation 3: Full name length
        if len(full_name) < 2 or len(full_name) > 100:
            flash("Full Name must be between 2 and 100 characters.", "warning")
            return render_template('auth/register.html', full_name=full_name, email=email), 400

        # Validation 4: Email format
        if not re.match(EMAIL_REGEX, email):
            flash("Please enter a valid academic or personal email address.", "warning")
            return render_template('auth/register.html', full_name=full_name, email=email), 400

        # Security Check 5: Minimum password length increased to 8 characters
        if len(password) < 8:
            flash("Password must be at least 8 characters long for enhanced security.", "warning")
            return render_template('auth/register.html', full_name=full_name, email=email), 400

        # Validation 6: Password confirmation match
        if password != confirm_password:
            flash("Passwords do not match. Please re-enter your password.", "warning")
            return render_template('auth/register.html', full_name=full_name, email=email), 400

        # Validation 7: Duplicate email check (Unique constraint protection)
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash(f"An account with the email '{email}' is already registered. Please sign in.", "danger")
            return render_template('auth/register.html', full_name=full_name, email=email), 409

        # Create new student user record (role strictly locked to 'student')
        new_user = User(
            full_name=full_name,
            email=email,
            role='student'
        )
        new_user.set_password(password)

        try:
            db.session.add(new_user)
            db.session.commit()
            flash("Registration successful! You can now sign in with your student credentials.", "success")
            return redirect(url_for('auth.login'))
        except Exception:
            db.session.rollback()
            flash("An error occurred while creating your account. Please try again.", "danger")
            return render_template('auth/register.html', full_name=full_name, email=email), 500

    return render_template('auth/register.html')


@auth_bp.route('/admin/create-faculty', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def admin_create_faculty():
    """
    Administrator-controlled endpoint to provision verified Faculty Guide accounts.
    Accessible only to users with role == 'admin'.
    """
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        if not full_name or not email or not password or not confirm_password:
            flash("All fields are required.", "warning")
            return render_template('auth/admin_create_faculty.html'), 400

        if len(password) < 8:
            flash("Faculty password must be at least 8 characters long.", "warning")
            return render_template('auth/admin_create_faculty.html'), 400

        if password != confirm_password:
            flash("Passwords do not match.", "warning")
            return render_template('auth/admin_create_faculty.html'), 400

        if not re.match(EMAIL_REGEX, email):
            flash("Please enter a valid email address.", "warning")
            return render_template('auth/admin_create_faculty.html'), 400

        if User.query.filter_by(email=email).first():
            flash(f"An account with email '{email}' already exists.", "danger")
            return render_template('auth/admin_create_faculty.html'), 409

        faculty_user = User(
            full_name=full_name,
            email=email,
            role='faculty'
        )
        faculty_user.set_password(password)

        try:
            db.session.add(faculty_user)
            db.session.commit()
            flash(f"Faculty Guide account for '{full_name}' ({email}) provisioned successfully.", "success")
            return redirect(url_for('auth.admin_create_faculty'))
        except Exception:
            db.session.rollback()
            flash("Database error occurred while creating faculty account.", "danger")
            return render_template('auth/admin_create_faculty.html'), 500

    faculty_list = User.query.filter_by(role='faculty').order_by(User.created_at.desc()).all()
    return render_template('auth/admin_create_faculty.html', faculty_list=faculty_list)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """
    Handles user authentication, password verification, and session setup.
    """
    if 'user_id' in session:
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        # Validation: Required fields
        if not email or not password:
            flash("Please provide both email address and password.", "warning")
            return render_template('auth/login.html', email=email), 400

        # Locate user record
        user = User.query.filter_by(email=email).first()

        # Check credentials
        if not user or not user.check_password(password):
            flash("Invalid email or password. Please verify your credentials.", "danger")
            return render_template('auth/login.html', email=email), 401

        # Security: Prevent Session Fixation attacks by resetting the session
        session.clear()

        # Initialize session state
        session['user_id'] = user.id
        session['user_name'] = user.full_name
        session['user_email'] = user.email
        session['user_role'] = user.role

        flash(f"Welcome back, {user.full_name}! You are signed in as {user.role.title()}.", "success")

        # Handle 'next' redirect securely (prevent Open Redirect vulnerability)
        next_url = request.args.get('next')
        if not next_url or not next_url.startswith('/') or next_url.startswith('//'):
            next_url = url_for('main.index')

        return redirect(next_url)

    return render_template('auth/login.html')


@auth_bp.route('/logout')
def logout():
    """
    Clears the active session and logs the user out.
    """
    session.clear()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for('main.index'))

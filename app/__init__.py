"""
SE ProjectHub - Application Factory and Extensions
--------------------------------------------------
This file initializes application extensions and constructs the Flask application
instance using the Application Factory Pattern (create_app).

Key Software Engineering Highlights:
- Low coupling: Extensions are created unbound and attached in create_app.
- Modular Blueprints: Each functional domain is isolated into its own package.
- Foreign Key Enforcement: SQLite foreign keys are explicitly activated.
- CSRF Protection: Initialized system-wide via Flask-WTF.
- Administrative Bootstrap: Secure CLI commands for creating faculty and admin accounts.
"""

import os
import click
from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect, CSRFError
from sqlalchemy import event
from sqlalchemy.engine import Engine
from config import Config

# Initialize extensions without binding to an app yet
db = SQLAlchemy()
csrf = CSRFProtect()

@event.listens_for(Engine, "connect")
def set_sqlite_foreign_keys(dbapi_connection, connection_record):
    """
    Enforce SQLite Foreign Key constraints.
    By default, SQLite disables foreign key validation. Listening to the Engine
    connect event ensures 'PRAGMA foreign_keys=ON' is executed on every database connection.
    """
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

def create_app(config_class=Config):
    """
    Application Factory: Creates and configures the Flask application.
    """
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Ensure the instance directory exists for SQLite database storage
    try:
        os.makedirs(app.instance_path, exist_ok=True)
    except OSError:
        pass

    # Initialize extensions with the application instance
    db.init_app(app)
    csrf.init_app(app)

    # Import models so SQLAlchemy registers tables
    with app.app_context():
        from app import models
        db.create_all()

    # Register CLI commands for database management and secure user provisioning
    register_commands(app)

    # Register Blueprints for all modules
    register_blueprints(app)

    # Register global error handlers (400, 403, 404, 500)
    register_error_handlers(app)

    # Context processor to make project metadata and session info available in all templates
    @app.context_processor
    def inject_global_metadata():
        return {
            'app_name': app.config.get('PROJECT_NAME', 'SE ProjectHub'),
            'app_version': app.config.get('PROJECT_VERSION', '1.0.0'),
            'academic_year': app.config.get('ACADEMIC_YEAR', '2026')
        }

    return app

def register_commands(app):
    """
    Registers custom Flask CLI commands for administrative and database operations.
    """
    @app.cli.command("init-db")
    def init_db_command():
        """Creates all database tables safely."""
        from app import models
        db.create_all()
        print("Database tables initialized successfully with SQLite foreign key enforcement.")

    @app.cli.command("migrate-db")
    def migrate_db_command():
        """Safely upgrades database schema by adding missing columns without deleting records."""
        from migrate_db import run_migration
        run_migration(app)

    @app.cli.command("create-faculty")
    @click.option("--name", prompt=True, help="Full Name of the faculty member")
    @click.option("--email", prompt=True, help="Faculty academic email address")
    @click.option("--password", prompt=True, hide_input=True, confirmation_prompt=True, help="Initial password (min 8 chars)")
    def create_faculty_command(name, email, password):
        """Administrator CLI command to securely provision a Faculty Guide account."""
        from app.models import User
        email_clean = email.strip().lower()

        if len(password) < 8:
            print("Error: Password must be at least 8 characters long.")
            return

        if User.query.filter_by(email=email_clean).first():
            print(f"Error: An account with email '{email_clean}' already exists.")
            return

        faculty_user = User(
            full_name=name.strip(),
            email=email_clean,
            role="faculty"
        )
        faculty_user.set_password(password)
        db.session.add(faculty_user)
        db.session.commit()
        print(f"Success: Faculty Guide account created for '{name}' ({email_clean}).")

    @app.cli.command("create-admin")
    @click.option("--name", prompt=True, help="Full Name of the administrator")
    @click.option("--email", prompt=True, help="Admin email address")
    @click.option("--password", prompt=True, hide_input=True, confirmation_prompt=True, help="Admin password (min 8 chars)")
    def create_admin_command(name, email, password):
        """CLI command to create a system Administrator account."""
        from app.models import User
        email_clean = email.strip().lower()

        if len(password) < 8:
            print("Error: Password must be at least 8 characters long.")
            return

        if User.query.filter_by(email=email_clean).first():
            print(f"Error: An account with email '{email_clean}' already exists.")
            return

        admin_user = User(
            full_name=name.strip(),
            email=email_clean,
            role="admin"
        )
        admin_user.set_password(password)
        db.session.add(admin_user)
        db.session.commit()
        print(f"Success: Administrator account created for '{name}' ({email_clean}).")

def register_blueprints(app):
    """
    Registers all modular Flask Blueprints into the application instance.
    """
    from app.blueprints.main.routes import main_bp
    from app.blueprints.auth.routes import auth_bp
    from app.blueprints.projects.routes import projects_bp
    from app.blueprints.requirements.routes import requirements_bp
    from app.blueprints.tasks.routes import tasks_bp
    from app.blueprints.sprints.routes import sprints_bp
    from app.blueprints.risks.routes import risks_bp
    from app.blueprints.qa.routes import qa_bp
    from app.blueprints.reports.routes import reports_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(projects_bp, url_prefix='/projects')
    app.register_blueprint(requirements_bp, url_prefix='/requirements')
    app.register_blueprint(tasks_bp, url_prefix='/tasks')
    app.register_blueprint(sprints_bp, url_prefix='/sprints')
    app.register_blueprint(risks_bp, url_prefix='/risks')
    app.register_blueprint(qa_bp, url_prefix='/qa')
    app.register_blueprint(reports_bp, url_prefix='/reports')

def register_error_handlers(app):
    """
    Registers custom error pages for user-friendly error handling.
    """
    @app.errorhandler(CSRFError)
    def handle_csrf_error(error):
        return render_template('errors/400.html', reason="Security Validation Failed: CSRF token missing, expired, or invalid. Please reload the page and submit again."), 400

    @app.errorhandler(400)
    def bad_request_error(error):
        return render_template('errors/400.html', reason=getattr(error, 'description', 'Invalid request.')), 400

    @app.errorhandler(403)
    def forbidden_error(error):
        return render_template('errors/403.html'), 403

    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()  # Rollback any pending database transactions on unhandled error
        return render_template('errors/500.html'), 500

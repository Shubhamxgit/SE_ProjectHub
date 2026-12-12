"""
SE ProjectHub - Database Models (Step 4)
----------------------------------------
Defines SQLAlchemy ORM models for:
1. User - System users (students, faculty guides, administrators)
2. Project - Academic software engineering projects
3. ProjectMember - Association table linking users to projects with project roles
4. Requirement - Software requirements with MoSCoW prioritization
5. Sprint - Agile sprints with goals and story point velocity
6. Task - Kanban task cards with workflow stages and Fibonacci estimates
7. Risk - Software risk register with automated (P x I) score calculation
8. TestCase - Test suites, steps, expected/actual results, Pass/Fail execution
9. Bug - Defect life cycle directly linked to failed test cases and requirements

Software Engineering Principles:
- Referential Integrity: Foreign keys with CASCADE or SET NULL maintain clean relationships.
- End-to-End Traceability: Requirement <-> Task <-> TestCase <-> Bug links are preserved.
- Encapsulation: Calculations (Risk score, Sprint progress) are encapsulated in models.
"""

from datetime import datetime, timezone
from app import db
from werkzeug.security import generate_password_hash, check_password_hash


class User(db.Model):
    """
    User Model
    Represents students, faculty project guides, and administrators.
    """
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='student')  # 'student', 'faculty', 'admin'
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    created_projects = db.relationship(
        'Project',
        back_populates='creator',
        cascade='all, delete-orphan',
        lazy='dynamic'
    )
    project_memberships = db.relationship(
        'ProjectMember',
        back_populates='user',
        cascade='all, delete-orphan',
        lazy='dynamic'
    )

    def set_password(self, password: str) -> None:
        """Hashes and stores the user's password using Scrypt."""
        self.password_hash = generate_password_hash(password, method='scrypt')

    def check_password(self, password: str) -> bool:
        """Verifies plain-text password against stored cryptographic hash."""
        return check_password_hash(self.password_hash, password)

    def is_faculty(self) -> bool:
        return self.role == 'faculty'

    def is_student(self) -> bool:
        return self.role == 'student'

    def is_admin(self) -> bool:
        return self.role == 'admin'

    def to_dict(self) -> dict:
        """Safe dictionary representation that strictly excludes password_hash."""
        return {
            'id': self.id,
            'full_name': self.full_name,
            'email': self.email,
            'role': self.role,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def __repr__(self) -> str:
        return f"<User {self.id}: {self.email} ({self.role})>"


class Project(db.Model):
    """
    Project Model
    Represents an academic software engineering project created by a student lead or faculty.
    """
    __tablename__ = 'projects'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(150), nullable=False)
    domain = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=True)
    objectives = db.Column(db.Text, nullable=True)
    repo_url = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(30), nullable=False, default='Planning')  # 'Planning', 'In Progress', 'Under Review', 'Completed'
    
    created_by = db.Column(
        db.Integer,
        db.ForeignKey('users.id', ondelete='CASCADE'),
        nullable=False
    )
    
    start_date = db.Column(db.Date, nullable=True)
    end_date = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    # Core Relationships
    creator = db.relationship('User', back_populates='created_projects')
    members = db.relationship(
        'ProjectMember',
        back_populates='project',
        cascade='all, delete-orphan',
        lazy='dynamic'
    )

    # SDLC Module Relationships
    requirements = db.relationship('Requirement', back_populates='project', cascade='all, delete-orphan', lazy='dynamic')
    sprints = db.relationship('Sprint', back_populates='project', cascade='all, delete-orphan', lazy='dynamic')
    tasks = db.relationship('Task', back_populates='project', cascade='all, delete-orphan', lazy='dynamic')
    risks = db.relationship('Risk', back_populates='project', cascade='all, delete-orphan', lazy='dynamic')
    test_cases = db.relationship('TestCase', back_populates='project', cascade='all, delete-orphan', lazy='dynamic')
    bugs = db.relationship('Bug', back_populates='project', cascade='all, delete-orphan', lazy='dynamic')

    def is_owner(self, user_id: int) -> bool:
        return self.created_by == user_id

    def is_lead(self, user_id: int) -> bool:
        if self.is_owner(user_id):
            return True
        membership = self.members.filter_by(user_id=user_id).first()
        return membership is not None and membership.project_role == 'Team Lead'

    def is_member(self, user_id: int) -> bool:
        if self.is_owner(user_id):
            return True
        return self.members.filter_by(user_id=user_id).first() is not None

    def get_member_role(self, user_id: int) -> str | None:
        membership = self.members.filter_by(user_id=user_id).first()
        if membership:
            return membership.project_role
        if self.is_owner(user_id):
            return 'Team Lead'
        return None

    def can_manage_team(self, user_id: int) -> bool:
        return self.is_lead(user_id)

    def can_edit(self, user_id: int) -> bool:
        return self.is_lead(user_id)

    def can_delete(self, user_id: int) -> bool:
        return self.is_owner(user_id)

    def __repr__(self) -> str:
        return f"<Project {self.id}: '{self.title}' (Status: {self.status})>"


class ProjectMember(db.Model):
    """
    ProjectMember Model
    Associates users with projects and assigns project-level roles.
    """
    __tablename__ = 'project_members'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id', ondelete='CASCADE'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    project_role = db.Column(db.String(30), nullable=False, default='Developer')  # 'Team Lead', 'Developer', 'Tester', 'Faculty Guide'
    joined_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    user = db.relationship('User', back_populates='project_memberships')
    project = db.relationship('Project', back_populates='members')

    __table_args__ = (
        db.UniqueConstraint('project_id', 'user_id', name='uq_project_member'),
    )

    def __repr__(self) -> str:
        return f"<ProjectMember Project={self.project_id}, User={self.user_id}, Role={self.project_role}>"


class Requirement(db.Model):
    """
    Requirement Model (Module 4)
    Captures functional and non-functional software specifications with MoSCoW prioritization.
    """
    __tablename__ = 'requirements'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    req_code = db.Column(db.String(20), nullable=False)  # e.g., 'REQ-001'
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id', ondelete='CASCADE'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(30), nullable=False, default='Functional')  # 'Functional', 'Non-Functional', 'Constraint'
    priority = db.Column(db.String(20), nullable=False, default='Must Have')  # 'Must Have', 'Should Have', 'Could Have', "Won't Have"
    status = db.Column(db.String(30), nullable=False, default='Draft')  # 'Draft', 'Approved', 'In Progress', 'Implemented', 'Verified'
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    project = db.relationship('Project', back_populates='requirements')
    tasks = db.relationship('Task', back_populates='requirement', lazy='dynamic')
    test_cases = db.relationship('TestCase', back_populates='requirement', lazy='dynamic')
    bugs = db.relationship('Bug', back_populates='requirement', lazy='dynamic')

    def __repr__(self) -> str:
        return f"<Requirement {self.req_code}: {self.title} ({self.priority})>"


class Sprint(db.Model):
    """
    Sprint Model (Module 6)
    Defines time-boxed Agile sprint iterations with goals and velocity calculations.
    """
    __tablename__ = 'sprints'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id', ondelete='CASCADE'), nullable=False)
    sprint_name = db.Column(db.String(100), nullable=False)
    goal = db.Column(db.Text, nullable=True)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='Planned')  # 'Planned', 'Active', 'Completed'
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    project = db.relationship('Project', back_populates='sprints')
    tasks = db.relationship('Task', back_populates='sprint', lazy='dynamic')

    @property
    def total_points(self) -> int:
        """Calculates committed story points in this sprint."""
        return sum(t.story_points for t in self.tasks.all())

    @property
    def completed_points(self) -> int:
        """Calculates completed story points (status == 'Done')."""
        return sum(t.story_points for t in self.tasks.filter_by(status='Done').all())

    @property
    def progress_percentage(self) -> int:
        """Returns integer completion percentage (0-100)."""
        tot = self.total_points
        return int((self.completed_points / tot) * 100) if tot > 0 else 0

    def __repr__(self) -> str:
        return f"<Sprint {self.id}: {self.sprint_name} ({self.status})>"


class Task(db.Model):
    """
    Task Model (Module 5)
    Represents an Agile Kanban card with workflow columns, assignee, and story points.
    """
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    task_code = db.Column(db.String(20), nullable=False)  # e.g., 'TSK-001'
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id', ondelete='CASCADE'), nullable=False)
    sprint_id = db.Column(db.Integer, db.ForeignKey('sprints.id', ondelete='SET NULL'), nullable=True)
    requirement_id = db.Column(db.Integer, db.ForeignKey('requirements.id', ondelete='SET NULL'), nullable=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    assigned_to = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    priority = db.Column(db.String(20), nullable=False, default='Medium')  # 'Low', 'Medium', 'High', 'Critical'
    story_points = db.Column(db.Integer, nullable=False, default=1)  # Fibonacci (1, 2, 3, 5, 8, 13)
    status = db.Column(db.String(30), nullable=False, default='Backlog')  # 'Backlog', 'To Do', 'In Progress', 'In Review', 'Done'
    deadline = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    project = db.relationship('Project', back_populates='tasks')
    sprint = db.relationship('Sprint', back_populates='tasks')
    requirement = db.relationship('Requirement', back_populates='tasks')
    assignee = db.relationship('User', foreign_keys=[assigned_to])
    bugs = db.relationship('Bug', back_populates='task', lazy='dynamic')

    def __repr__(self) -> str:
        return f"<Task {self.task_code}: {self.title} [{self.status}]>"


class Risk(db.Model):
    """
    Risk Model (Module 7)
    Maintains the project risk exposure register with automated Score = Probability x Impact.
    """
    __tablename__ = 'risks'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    risk_code = db.Column(db.String(20), nullable=False)  # e.g., 'RSK-001'
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id', ondelete='CASCADE'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False, default='Technical')  # 'Technical', 'Schedule', 'Resource', 'Operational'
    probability = db.Column(db.Integer, nullable=False, default=3)  # Scale 1-5
    impact = db.Column(db.Integer, nullable=False, default=3)       # Scale 1-5
    risk_score = db.Column(db.Integer, nullable=False, default=9)   # P x I (1-25)
    mitigation = db.Column(db.Text, nullable=False)                 # Preventative plan
    contingency = db.Column(db.Text, nullable=True)                 # If risk materializes
    owner_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    status = db.Column(db.String(30), nullable=False, default='Identified')  # 'Identified', 'Open', 'Mitigated', 'Closed'
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    project = db.relationship('Project', back_populates='risks')
    owner = db.relationship('User', foreign_keys=[owner_id])

    @property
    def level(self) -> str:
        """Determines risk severity level based on score (1-25)."""
        score = self.risk_score
        if score <= 6:
            return 'Low'
        elif score <= 12:
            return 'Medium'
        elif score <= 19:
            return 'High'
        return 'Critical'

    @property
    def badge_class(self) -> str:
        """Bootstrap badge class based on risk level."""
        lvl = self.level
        if lvl == 'Low':
            return 'bg-success'
        elif lvl == 'Medium':
            return 'bg-warning text-dark'
        elif lvl == 'High':
            return 'bg-danger'
        return 'bg-dark text-white'

    def __repr__(self) -> str:
        return f"<Risk {self.risk_code}: {self.title} (Score: {self.risk_score} - {self.level})>"


class TestCase(db.Model):
    """
    TestCase Model (Module 8)
    Software testing suite tracking preconditions, test steps, expected/actual results, and pass/fail states.
    """
    __tablename__ = 'test_cases'
    __test__ = False  # Prevent pytest from treating this model as a test suite

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    tc_code = db.Column(db.String(20), nullable=False)  # e.g., 'TC-001'
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id', ondelete='CASCADE'), nullable=False)
    requirement_id = db.Column(db.Integer, db.ForeignKey('requirements.id', ondelete='SET NULL'), nullable=True)
    title = db.Column(db.String(150), nullable=False)
    pre_conditions = db.Column(db.Text, nullable=True)
    test_steps = db.Column(db.Text, nullable=False)
    expected_result = db.Column(db.Text, nullable=False)
    actual_result = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), nullable=False, default='Untested')  # 'Untested', 'Passed', 'Failed', 'Blocked'
    executed_by = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    executed_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    project = db.relationship('Project', back_populates='test_cases')
    requirement = db.relationship('Requirement', back_populates='test_cases')
    executor = db.relationship('User', foreign_keys=[executed_by])
    bugs = db.relationship('Bug', back_populates='test_case', lazy='dynamic')

    def __repr__(self) -> str:
        return f"<TestCase {self.tc_code}: {self.title} [{self.status}]>"


class Bug(db.Model):
    """
    Bug Model (Module 8)
    Defect tracking directly linked to failed test cases, tasks, and requirements for RTM traceability.
    """
    __tablename__ = 'bugs'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    bug_code = db.Column(db.String(20), nullable=False)  # e.g., 'BUG-001'
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id', ondelete='CASCADE'), nullable=False)
    test_case_id = db.Column(db.Integer, db.ForeignKey('test_cases.id', ondelete='SET NULL'), nullable=True)
    task_id = db.Column(db.Integer, db.ForeignKey('tasks.id', ondelete='SET NULL'), nullable=True)
    requirement_id = db.Column(db.Integer, db.ForeignKey('requirements.id', ondelete='SET NULL'), nullable=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    severity = db.Column(db.String(20), nullable=False, default='Major')  # 'Trivial', 'Minor', 'Major', 'Blocker'
    priority = db.Column(db.String(20), nullable=False, default='Medium')  # 'Low', 'Medium', 'High', 'Critical'
    status = db.Column(db.String(30), nullable=False, default='New')      # 'New', 'Assigned', 'In Progress', 'Resolved', 'Closed'
    reported_by = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    assigned_to = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    project = db.relationship('Project', back_populates='bugs')
    test_case = db.relationship('TestCase', back_populates='bugs')
    task = db.relationship('Task', back_populates='bugs')
    requirement = db.relationship('Requirement', back_populates='bugs')
    reporter = db.relationship('User', foreign_keys=[reported_by])
    assignee = db.relationship('User', foreign_keys=[assigned_to])

    def __repr__(self) -> str:
        return f"<Bug {self.bug_code}: {self.title} ({self.severity} - {self.status})>"

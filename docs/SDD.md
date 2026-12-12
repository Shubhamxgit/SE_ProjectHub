# Software Design Document (SDD) & System Architecture
## SE ProjectHub – Student Software Project Management System
**Document Identifier:** SE-PROJECTHUB-SDD-V1.0  
**Architectural Style:** 3-Tier Layered Model-View-Controller (MVC)  
**Academic Year:** 2026  
**Status:** Implemented & Verified  

---

## 1. Architectural Overview

**SE ProjectHub** is designed following the **3-Tier Layered MVC (Model-View-Controller)** pattern. This architectural pattern isolates presentation, application business logic, and database persistence into decoupled layers.

```mermaid
flowchart TD
    subgraph PresentationTier ["1. Presentation Tier (Client / Browser)"]
        HTML["Jinja2 HTML Templates"]
        BS["Bootstrap 5 UI Components"]
        ChartJS["Chart.js Dynamic Graphs"]
        CSS["Custom Style (style.css)"]
    end

    subgraph ControllerTier ["2. Application Controller Tier (Flask WSGI)"]
        Factory["Flask Application Factory (create_app)"]
        Config["Configuration Management (config.py)"]
        AuthDecorators["Security Decorators (@login_required, @project_access_required, @role_required)"]
        CSRF["Flask-WTF CSRF Protection"]

        subgraph Blueprints ["Modular Blueprints"]
            BP_Main["main_bp (/)"]
            BP_Auth["auth_bp (/auth)"]
            BP_Projects["projects_bp (/projects)"]
            BP_Req["requirements_bp (/requirements)"]
            BP_Tasks["tasks_bp (/tasks)"]
            BP_Sprints["sprints_bp (/sprints)"]
            BP_Risks["risks_bp (/risks)"]
            BP_QA["qa_bp (/qa)"]
            BP_Reports["reports_bp (/reports)"]
        end
    end

    subgraph PersistenceTier ["3. Data Persistence Tier (ORM & Storage)"]
        ORM["SQLAlchemy ORM (app.models)"]
        FKListener["Engine Event Listener (PRAGMA foreign_keys=ON)"]
        DB[(SQLite Database: se_projecthub.db)]
        Migrate["Safe Migration Engine (migrate_db.py)"]
    end

    PresentationTier <--> |HTTP Requests / Form Data / JSON| ControllerTier
    ControllerTier <--> |Session & CSRF State| PresentationTier
    ControllerTier <--> |ORM Queries, Inserts, Updates| PersistenceTier
    PersistenceTier <--> |Relational Records & Enforced FKs| DB
```

---

## 2. Key Software Engineering Principles Applied

1. **Low Coupling & High Cohesion:**
   * Each SDLC module is packaged as an independent Flask Blueprint (`app/blueprints/<module>`) with dedicated routing, views, and templates.
   * Extensions (`db = SQLAlchemy()`, `csrf = CSRFProtect()`) are instantiated unbound and attached during application factory initialization (`create_app()`).
2. **Defense-in-Depth Security:**
   * Server-side authentication checks via `@login_required`.
   * Stale-session verification against live database records.
   * Role-based access control via `@role_required`.
   * Project boundary isolation via `@project_access_required` and `check_project_access()`.
   * Cryptographic CSRF token validation on all state-changing `POST` submissions.
3. **Database Integrity & Cascading:**
   * Explicit foreign key activation on SQLite connections.
   * Cascade rules (`all, delete-orphan`) clean up child artifacts when a project is deleted.
4. **Idempotent Data Migrations:**
   * Safe migration script (`migrate_db.py`) adds missing columns dynamically without altering existing tables or purging user data.

---

## 3. Subsystem & Blueprint Decomposition

### 3.1 Main Controller (`main_bp`)
* **Path:** `app/blueprints/main/routes.py`
* **Route:** `/`
* **Responsibilities:**
  * Serves the root dashboard.
  * For authenticated users: computes and renders 7 live project management analytics metrics with Chart.js charts.
  * For unauthenticated visitors: displays the system architecture overview, syllabus alignment, and implementation badges.

### 3.2 Authentication & Security Subsystem (`auth_bp`)
* **Path:** `app/blueprints/auth/`
* **Routes:** `/auth/register`, `/auth/login`, `/auth/logout`, `/auth/provision-faculty`
* **Responsibilities:**
  * Handles student registration (strictly roles `student`).
  * Enforces password length ($\ge 8$ chars) and password confirmation matching.
  * Validates credentials using `werkzeug.security.check_password_hash`.
  * Manages session variables (`user_id`, `user_role`, `user_name`, `user_email`).
  * Provides CLI commands (`flask create-faculty`, `flask create-admin`) for privileged accounts.

### 3.3 Project & Team Management Subsystem (`projects_bp`)
* **Path:** `app/blueprints/projects/routes.py`
* **Routes:** `/projects/`, `/projects/create`, `/projects/<id>`, `/projects/<id>/edit`, `/projects/<id>/delete`, `/projects/<id>/team/add`, `/projects/<id>/team/<uid>/remove`
* **Responsibilities:**
  * Projects portfolio roster filtered by user membership or creation ownership.
  * Project CRUD operations with date sequence validations.
  * Team member allocation with student email search API.
  * Role assignment (`Team Lead`, `Developer`, `Tester`, `Faculty Guide`).

### 3.4 Requirements Engineering Subsystem (`requirements_bp`)
* **Path:** `app/blueprints/requirements/routes.py`
* **Routes:** `/requirements/`, `/requirements/create`, `/requirements/<id>/edit`, `/requirements/<id>/delete`
* **Responsibilities:**
  * Auto-generates human-readable requirement codes (`REQ-001`, `REQ-002`, etc.).
  * Classification by Category (`Functional`, `Non-Functional`, `Constraint`).
  * MoSCoW prioritization distribution.
  * Lifecycle progression (`Draft` $\rightarrow$ `Approved` $\rightarrow$ `In Progress` $\rightarrow$ `Implemented` $\rightarrow$ `Verified`).

### 3.5 Agile Kanban Task Execution Subsystem (`tasks_bp`)
* **Path:** `app/blueprints/tasks/routes.py`
* **Routes:** `/tasks/`, `/tasks/create`, `/tasks/<id>/move`, `/tasks/<id>/edit`, `/tasks/<id>/delete`
* **Responsibilities:**
  * 5-column Kanban board (`Backlog`, `To Do`, `In Progress`, `In Review`, `Done`).
  * Story points estimation with Fibonacci sequence ($1, 2, 3, 5, 8, 13$).
  * Persists column transitions via standard form submission or AJAX JSON requests.
  * Assigns tasks to team members and links to parent requirements/sprints.

### 3.6 Sprint Planning Subsystem (`sprints_bp`)
* **Path:** `app/blueprints/sprints/routes.py`
* **Routes:** `/sprints/`, `/sprints/create`, `/sprints/<id>/edit`, `/sprints/<id>/assign-tasks`, `/sprints/<id>/delete`
* **Responsibilities:**
  * Time-boxed iterations with start and end dates.
  * Backlog-to-sprint task allocation.
  * Dynamic computation of `total_points`, `completed_points`, and `progress_percentage`.
  * Team velocity computation across completed sprint cycles.

### 3.7 Risk Management Subsystem (`risks_bp`)
* **Path:** `app/blueprints/risks/routes.py`
* **Routes:** `/risks/`, `/risks/create`, `/risks/<id>/edit`, `/risks/<id>/delete`
* **Responsibilities:**
  * Proactive risk identification across Technical, Schedule, Resource, and Operational domains.
  * Automatic calculation of Risk Exposure Score ($Score = P \times I$).
  * Automatic severity tier mapping: Low, Medium, High, Critical.
  * Preventative mitigation and contingency fallback plans documentation.

### 3.8 Software Quality Assurance & Defect Tracking Subsystem (`qa_bp`)
* **Path:** `app/blueprints/qa/routes.py`
* **Routes:** `/qa/`, `/qa/test-cases/create`, `/qa/test-cases/<id>/execute`, `/qa/test-cases/<id>/delete`, `/qa/bugs/create`, `/qa/bugs/<id>/edit`, `/qa/bugs/<id>/delete`
* **Responsibilities:**
  * Formal test script authoring linked to functional requirements.
  * Execution recording (`Passed`, `Failed`, `Untested`, `Blocked`) with actual results.
  * **Automated Defect Generation:** Auto-creates linked `Bug` (`BUG-XXX`) upon test execution failure.
  * Defect resolution lifecycle management (`New` $\rightarrow$ `Assigned` $\rightarrow$ `In Progress` $\rightarrow$ `Resolved` $\rightarrow$ `Closed`).

### 3.9 Reporting, Analytics & RTM Subsystem (`reports_bp`)
* **Path:** `app/blueprints/reports/routes.py` & `utils.py`
* **Routes:** `/reports/` (alias `/reports/rtm`), `/reports/export-csv`, `/reports/print`, `/reports/analytics`
* **Responsibilities:**
  * Assembles end-to-end traceability matrix: $Req \rightarrow Task \rightarrow Test \rightarrow Bug$.
  * Analyzes traceability gaps (unassigned tasks, missing tests, failed tests, active bugs).
  * Streams RFC 4180 CSV exports.
  * Generates print-ready Academic Viva Defense reports with examiner evaluation blocks.

---

## 4. Security Architecture & Threat Mitigation

| Threat Vector | Mitigation Mechanism | Implementation Location |
|---|---|---|
| **Cross-Site Scripting (XSS)** | `SESSION_COOKIE_HTTPONLY = True`, Jinja2 auto-escaping on all variables. | `config.py`, templates |
| **Cross-Site Request Forgery (CSRF)** | `Flask-WTF` CSRF token enforcement on all POST requests; `SESSION_COOKIE_SAMESITE = 'Lax'`. | `app/__init__.py`, `base.html` |
| **Credential Compromise** | Cryptographic Scrypt password hashing with individual salt strings; hashes never returned in responses or templates. | `app/models.py` (`set_password`, `to_dict`) |
| **Privilege Escalation** | Role enforcement checked directly against database records, preventing stale-session exploitation. | `app/blueprints/auth/utils.py` (`@role_required`) |
| **Cross-Project Data Leakage** | Project authorization decorators check user ownership or membership before serving records. | `app/blueprints/auth/utils.py` (`@project_access_required`) |
| **SQL Injection** | Parameterized queries managed via SQLAlchemy ORM; zero raw string interpolation. | System-wide models & queries |

---

## 5. User Interface & Layout Hierarchy

```mermaid
graph TD
    Base["base.html (Master Shell: Sticky Navbar, Collapsible Sidebar, Flash Container, Footer)"]
    
    Base --> MainView["main/index.html (Dashboard Analytics & Syllabus Modules)"]
    Base --> AuthViews["auth/*.html (Login, Register, Provisioning)"]
    Base --> ProjectViews["projects/*.html (Roster, Creation, Workspace Detail)"]
    Base --> ReqViews["requirements/*.html (Catalog, Create, Edit)"]
    Base --> TaskViews["tasks/*.html (Kanban Board, Create, Edit)"]
    Base --> SprintViews["sprints/*.html (Sprint Plan, Task Allocation)"]
    Base --> RiskViews["risks/*.html (Risk Register, Score Matrix)"]
    Base --> QAViews["qa/*.html (Test Cases, Execution Modal, Bug Tracker)"]
    Base --> ReportViews["reports/index.html (RTM Matrix & Filter Engine)"]
    
    ReportViews -.-> PrintView["reports/print.html (Standalone Landscape Viva Layout)"]
```


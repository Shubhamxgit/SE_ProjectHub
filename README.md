# SE ProjectHub – Student Software Project Management System
> **Academic Software Engineering Capstone Project**  
> *Built with Python Flask, SQLite, and Bootstrap 5*

---

## 📌 Project Overview
**SE ProjectHub** is a web-based project management system specifically designed to guide college students and academic project teams through the complete **Software Development Life Cycle (SDLC)**. 

Unlike generic todo apps or over-complicated enterprise platforms, **SE ProjectHub** aligns directly with college Software Engineering curricula—integrating formal **Requirements Engineering (MoSCoW)**, **Agile Sprints**, **Visual Kanban Task Boards**, **Mathematical Risk Matrices**, **Test Case Execution**, and **Requirements Traceability Matrices (RTM)** for academic project viva evaluations.

---

## 🛠️ Technology Stack
* **Frontend:** HTML5, CSS3, JavaScript, Bootstrap 5, Bootstrap Icons
* **Backend:** Python 3 (Flask Application Factory & Blueprints)
* **Database:** SQLite (with enforced Foreign Key constraints via SQLAlchemy)
* **Testing:** Pytest (Security and Architecture verification suite)
* **Architecture:** 3-Tier Layered Model-View-Controller (MVC)

---

## 📁 Project Directory Structure (Step 1 Completed)

```
SE_ProjectHub/
│
├── config.py                   # Centralized configuration (Security, Sessions, DB URI)
├── run.py                      # Application launch entry point
├── requirements.txt            # Python dependencies
├── README.md                   # Setup and architecture documentation
│
├── app/
│   ├── __init__.py             # Application Factory (create_app), SQLite FKs listener, Blueprints
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css       # Custom styles, responsive sidebar, cards, badges
│   │   └── js/
│   │       └── main.js         # Mobile sidebar toggling, auto-dismissing alerts
│   │
│   ├── templates/
│   │   ├── base.html           # Master layout with Bootstrap 5, sidebar, and navbar
│   │   ├── main/
│   │   │   └── index.html      # System Architecture dashboard & modules catalog
│   │   ├── shared/
│   │   │   └── module_placeholder.html # Scaffolding view for upcoming Agile sprints
│   │   └── errors/
│   │       ├── 404.html        # Custom 404 Not Found handler
│   │       └── 500.html        # Custom 500 Internal Server Error handler
│   │
│   └── blueprints/             # Modular controllers (Blueprints)
│       ├── main/               # Root homepage & system overview
│       ├── auth/               # User authentication, hashing & session protection
│       │   └── utils.py        # RBAC decorators and password security utilities
│       ├── projects/           # Project management & team workspace
│       ├── requirements/       # Requirements catalog & MoSCoW prioritization
│       ├── tasks/              # Agile Kanban board & story points
│       ├── sprints/            # Sprint cycles & velocity tracking
│       ├── risks/              # Risk register & exposure score calculation
│       ├── qa/                 # Test cases & defect/bug tracking
│       └── reports/            # RTM matrix & viva evaluation exports
│
└── tests/
    └── test_step1.py           # Automated test suite (6 security & architecture tests)
```

---

## 🚀 Step-by-Step Local Setup & Execution Guide

### 1. Prerequisites
Ensure you have **Python 3.8+** installed on your system. You can verify this in your terminal:
```bash
python --version
```

### 2. Set Up a Virtual Environment (Recommended)
Creating an isolated virtual environment prevents conflicts with existing Python packages.

* **On Windows (PowerShell / Command Prompt):**
  ```powershell
  # 1. Create a virtual environment named 'venv'
  python -m venv venv

  # 2. Activate the virtual environment
  .\venv\Scripts\activate
  ```

* **On macOS / Linux:**
  ```bash
  # 1. Create a virtual environment named 'venv'
  python3 -m venv venv

  # 2. Activate the virtual environment
  source venv/bin/activate
  ```

### 3. Install Required Dependencies
With your virtual environment activated, install the required packages:
```bash
pip install -r requirements.txt
```

### 4. Run the Automated Test Suite
Verify that all security headers, SQLite foreign key enforcement, registration, login, RBAC, project management, team allocation, SDLC modules (Requirements, Kanban, Sprints, Risks, QA), Dashboard Analytics, and RTM tests pass:
```bash
python -m pytest tests/
```
*(All 136 tests should report green / passed).*

### 5. Initialize Database (Optional)
Tables are automatically verified and created when the application starts, but you can also explicitly initialize or reset them:
```bash
flask --app run.py init-db
```

### 6. Launch the Application
Start the Flask development server:
```bash
python run.py
```

Open your browser and navigate to:
```
http://127.0.0.1:5000/
```

---

## 📊 Modules & Capabilities Implemented (Steps 1–5 Complete)

1. **User Authentication & RBAC (Step 2):** Secure registration, Scrypt hashing, CSRF protection, session hardening.
2. **Project Portfolio & Team Workspace (Step 3):** Project creation, team member search by email, project roles (`Team Lead`, `Developer`, `Tester`, `Faculty Guide`).
3. **Requirements Engineering (Step 4, Module 4):** Automated `REQ-XXX` codes, MoSCoW prioritization, functional & non-functional categorization, lifecycle tracking.
4. **Agile Kanban Board (Step 4, Module 5):** 5-stage visual workflow (`Backlog`, `To Do`, `In Progress`, `In Review`, `Done`), Fibonacci story points (1, 2, 3, 5, 8, 13), stage moves with SQLite persistence.
5. **Sprint Management (Step 4, Module 6):** Time-boxed iterations, milestone dates, backlog task allocation, sprint velocity, and story point completion tracking.
6. **Software Risk Register (Step 4, Module 7):** Automated Risk Score calculation ($P \times I$, scale 1–25), 4-tier exposure levels (`Low`, `Medium`, `High`, `Critical`), preventative mitigation and contingency documentation.
7. **Software Testing & Defect Tracking (Step 4, Module 8):** Test case authoring, execution results recording (`Passed`, `Failed`, `Untested`, `Blocked`), and **automated defect generation** (`BUG-XXX`) upon test case execution failure.
8. **Dashboard Analytics (Step 5, Module 9):** Live project management metrics (Projects by status, MoSCoW distribution, Kanban stage breakdown, sprint velocity, risk exposure, QA pass rate, open bugs by severity/status) with Chart.js visual graphs.
9. **Requirements Traceability Matrix (RTM) (Step 5, Module 10):** End-to-end forward and backward traceability (`Requirement` &rarr; `Task` &rarr; `TestCase` &rarr; `Bug`), automated detection of unassigned specifications and defect hazards, CSV export, and print-ready academic viva defense portfolios.

---

## 🛡️ Implemented Security & Engineering Standards

1. **Application Factory Pattern (`create_app` in `app/__init__.py`):**
   * Decouples application creation from global state, making testing and modular scaling seamless.

2. **SQLite Foreign Key Enforcement:**
   * SQLite by default does not check foreign key constraints. We activated an engine connect listener that automatically runs `PRAGMA foreign_keys=ON;` on every connection to maintain relational database integrity.

3. **Session Hardening & Cookie Protection:**
   * `SESSION_COOKIE_HTTPONLY = True`: Blocks malicious JavaScript from reading session cookies (XSS defense).
   * `SESSION_COOKIE_SAMESITE = 'Lax'`: Mitigates Cross-Site Request Forgery (CSRF).
   * `PERMANENT_SESSION_LIFETIME = 8 Hours`: Idle timeout for student/faculty sessions.
   * `session.clear()` on login and logout prevents session fixation attacks.

4. **Cryptographic Password Security (`app/models.py` & `app/blueprints/auth/utils.py`):**
   * Uses Werkzeug's modern Scrypt password hashing with unique salts (`user.set_password()` and `user.check_password()`).

5. **Role-Based Access Control (RBAC):**
   * Enforced via `@role_required('faculty', 'student')` to protect faculty-only evaluation portals.

6. **Project Ownership & Membership Authorization:**
   * Enforced via `@project_access_required` and `check_project_access()` to prevent unauthorized cross-project data leakage. Non-members receive a 403 Forbidden response.

7. **Database Models & Constraints:**
   * `User`: Stores credentials with unique email constraint and index.
   * `Project`: Tracks academic projects linked to creators with cascading delete rules.
   * `ProjectMember`: Many-to-many relationship linking users to projects with unique constraint `(project_id, user_id)`.
   * `Requirement`, `Sprint`, `Task`, `Risk`, `TestCase`, `Bug`: Relational models maintaining referential integrity across SDLC artifacts.

---

## 📖 Comprehensive Project Documentation (Step 6)
Full software engineering lifecycle documentation is available in the [`docs/`](file:///c:/Users/singh/Desktop/SE_ProjectHub/docs/README.md) directory:
* **[Master Documentation Index](file:///c:/Users/singh/Desktop/SE_ProjectHub/docs/README.md)**
* **[Software Requirements Specification (SRS)](file:///c:/Users/singh/Desktop/SE_ProjectHub/docs/SRS.md):** IEEE 830-1998 standard specification.
* **[Software Design Document (SDD)](file:///c:/Users/singh/Desktop/SE_ProjectHub/docs/SDD.md):** Architectural patterns, 9 Blueprints, and UI hierarchy.
* **[UML Diagrams](file:///c:/Users/singh/Desktop/SE_ProjectHub/docs/UML_DIAGRAMS.md):** UML 2.5 Use Case, Class, Sequence, and Activity diagrams.
* **[Data Flow Diagrams (DFD)](file:///c:/Users/singh/Desktop/SE_ProjectHub/docs/DFD.md):** Context Level 0, Level 1, and Level 2 execution diagrams.
* **[Database Schema & Data Dictionary](file:///c:/Users/singh/Desktop/SE_ProjectHub/docs/DATABASE_SCHEMA.md):** Full table schemas, column types, FKs, and indexes.
* **[Requirements Traceability Guide](file:///c:/Users/singh/Desktop/SE_ProjectHub/docs/RTM_GUIDE.md):** RTM engine, gap analysis, and CSV/Print export.
* **[Software Test Plan (STP)](file:///c:/Users/singh/Desktop/SE_ProjectHub/docs/TEST_PLAN.md):** IEEE 829 test strategy & catalog of all 136 tests.
* **[Installation & User Guide](file:///c:/Users/singh/Desktop/SE_ProjectHub/docs/USER_GUIDE.md):** Setup, CLI commands (`flask migrate-db`), and role workflows.
* **[Limitations & Future Work](file:///c:/Users/singh/Desktop/SE_ProjectHub/docs/LIMITATIONS_AND_FUTURE_WORK.md):** System boundaries and 4-phase roadmap.
* **[Academic Report & Viva Presentation](file:///c:/Users/singh/Desktop/SE_ProjectHub/docs/ACADEMIC_REPORT_AND_PRESENTATION.md):** 9-chapter thesis structure & 15-min viva outline.

---

## 🗺️ Next Steps (Roadmap)
* [x] **Step 1:** Foundation & Modular Architecture (Flask factory, Blueprints, base layout)
* [x] **Step 2:** Database Models, User Authentication, RBAC, and Project Authorization
* [x] **Step 3:** Project Creation, Workspace Switching, and Team Member Allocation
* [x] **Step 4:** Requirements Specification (MoSCoW), Agile Kanban Board, Sprints, Risk Matrix, and Testing/Bug Tracking
* [x] **Step 5:** Progress Dashboard Analytics (Chart.js), Automated RTM Report, CSV Export & Printable Defense Portfolio
* [x] **Step 6:** Project Documentation & Academic Presentation (SRS, SDD, UML, DFD, Schema, RTM Guide, Test Plan, User Guide, Thesis Structure, Defense Viva)


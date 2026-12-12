# Software Requirements Specification (SRS)
## SE ProjectHub – Student Software Project Management System
**Document Identifier:** SE-PROJECTHUB-SRS-V1.0  
**Standard:** Adhering to IEEE Std 830-1998 / ISO/IEC/IEEE 29148  
**Academic Year:** 2026  
**Status:** Approved & Implemented (Steps 1–5 Complete)  

---

## 1. Introduction

### 1.1 Purpose
This Software Requirements Specification (SRS) document provides a complete description of the functional, non-functional, interface, and behavioral requirements for **SE ProjectHub** (Student Software Project Management System). It serves as the primary contract between student development teams, academic project evaluators, and internal faculty guides.

### 1.2 Document Conventions
* **FR-X.Y:** Functional Requirement identifier (Module $X$, Requirement $Y$).
* **NFR-Z:** Non-Functional Requirement identifier.
* **MoSCoW:** Prioritization schema (*Must Have*, *Should Have*, *Could Have*, *Won't Have*).
* **Keywords:** The terms *shall*, *must*, and *required* indicate mandatory specifications.

### 1.3 Intended Audience
* **Student Developers & Team Leads:** Primary developers managing sprint backlogs, tasks, and test scripts.
* **Faculty Project Guides & Mentors:** Academic advisors reviewing progress, sprint velocities, and risk logs.
* **External Examiners:** Viva defense committee evaluating software engineering rigor and Requirements Traceability.

### 1.4 Product Scope
SE ProjectHub is a localized, web-based software engineering platform. It standardizes the Software Development Life Cycle (SDLC) for academic capstone projects by unifying:
1. User Authentication & Role-Based Access Control (RBAC).
2. Project Portfolio Management.
3. Team Allocation & Role Governance.
4. Requirements Engineering with MoSCoW Prioritization.
5. Agile Kanban Task Execution with Fibonacci Story Points.
6. Time-Boxed Sprint Management & Velocity Tracking.
7. Software Risk Management & Mathematical Risk Exposure Matrix.
8. Quality Assurance (QA) Testing & Automated Defect Logging.
9. Executive Health Dashboard & Visual Metrics.
10. End-to-End Requirements Traceability Matrix (RTM) & Viva Defense Reporting.

---

## 2. Overall Description

### 2.1 Product Perspective
SE ProjectHub operates as an autonomous, self-contained 3-tier Layered MVC application. It does not depend on cloud vendors, expensive SaaS licenses, or complex multi-container orchestrators, allowing students to install, run, and defend their projects on standard laboratory workstations.

```mermaid
graph TD
    UI["Presentation Layer (Bootstrap 5, Jinja2, Chart.js)"]
    CTRL["Application Controller Layer (Flask Blueprints & WSGI)"]
    DATA["Persistence Layer (Flask-SQLAlchemy ORM & SQLite)"]

    UI <--> |HTTP / JSON / HTML| CTRL
    CTRL <--> |ORM Queries & FK Enforced PRAGMA| DATA
```

### 2.2 User Classes & Personas
1. **Student Developer / Tester (`student`):**
   * Can create student-led projects (becomes `Team Lead`).
   * Can be assigned as `Developer` or `Tester` on team projects.
   * Can author requirements, move Kanban cards, execute test cases, and log bugs.
   * *Restriction:* Cannot access other students' unrelated projects.
2. **Faculty Project Guide (`faculty`):**
   * Provisioned securely by an administrator (or via CLI).
   * Can be assigned as `Faculty Guide` to student projects.
   * Can inspect project analytics, review RTM matrix, and audit test runs.
3. **System Administrator (`admin`):**
   * Possesses global system visibility across all academic projects.
   * Provisions faculty accounts and oversees institutional project rosters.

### 2.3 Operating Environment
* **Platform:** Cross-platform (Windows 10/11, Ubuntu/Linux, macOS).
* **Runtime:** Python 3.8+ (tested on Python 3.13).
* **Framework:** Flask 3.0+, Flask-SQLAlchemy 3.1+, Flask-WTF 1.2+, Werkzeug 3.0+.
* **Database Engine:** SQLite 3 with `PRAGMA foreign_keys = ON`.
* **Client Browser:** Modern web browsers (Chrome, Edge, Firefox, Safari) with JavaScript enabled.

### 2.4 Design & Implementation Constraints
* **C-1 (Local First):** Zero required external network dependencies for database or app server.
* **C-2 (Security Minimums):** Minimum 8-character passwords with cryptographic Scrypt hashing.
* **C-3 (Referential Integrity):** SQLite foreign key constraints must be active on every database connection.
* **C-4 (CSRF Defense):** All state-changing requests (`POST`) must validate CSRF tokens.

---

## 3. Specific Functional Requirements (By Module)

### Module 1: User Registration, Login & Role Security
* **FR-1.1:** Public registration shall be strictly restricted to `student` accounts.
* **FR-1.2:** Faculty accounts shall be provisioned exclusively via administrator CLI or admin workflows.
* **FR-1.3:** Passwords must be at least 8 characters long and hashed using Scrypt (`werkzeug.security`).
* **FR-1.4:** Sessions shall use `HttpOnly` and `SameSite=Lax` cookies; invalid sessions must be purged.
* **FR-1.5:** Password hashes must never be serialized or rendered in templates or API responses.

### Module 2: Project Management
* **FR-2.1:** Users shall create projects specifying Title (3–150 chars), Domain (2–50 chars), Description, Objectives, Repo URL, Status, Start Date, and End Date.
* **FR-2.2:** End date must not precede start date.
* **FR-2.3:** Project creator is automatically registered as owner and assigned the `Team Lead` role.
* **FR-2.4:** Project statuses supported: `Planning`, `In Progress`, `Under Review`, `Completed`.
* **FR-2.5:** Only project owners may delete a project; deleting cascades cleanly to child records.

### Module 3: Team Allocation & Project Roles
* **FR-3.1:** Project leads can search registered students by email.
* **FR-3.2:** Members can be assigned roles: `Team Lead`, `Developer`, `Tester`, `Faculty Guide`.
* **FR-3.3:** Duplicate memberships in the same project are prohibited via unique constraint `(project_id, user_id)`.
* **FR-3.4:** Project owner cannot be removed from their own project.

### Module 4: Requirements Engineering & MoSCoW Prioritization
* **FR-4.1:** System shall assign sequential human-readable codes (`REQ-001`, `REQ-002`, etc.).
* **FR-4.2:** Each requirement must support categories: `Functional`, `Non-Functional`, `Constraint`.
* **FR-4.3:** MoSCoW priorities supported: `Must Have`, `Should Have`, `Could Have`, `Won't Have`.
* **FR-4.4:** Lifecycle statuses supported: `Draft`, `Approved`, `In Progress`, `Implemented`, `Verified`.
* **FR-4.5:** Title must be between 3 and 150 characters; description is mandatory.

### Module 5: Agile Kanban Board Task Management
* **FR-5.1:** System shall assign unique task codes (`TSK-001`, `TSK-002`, etc.).
* **FR-5.2:** 5-stage workflow stages: `Backlog`, `To Do`, `In Progress`, `In Review`, `Done`.
* **FR-5.3:** Story points must adhere to the Fibonacci sequence: `1, 2, 3, 5, 8, 13`.
* **FR-5.4:** Tasks can be linked to a parent `Requirement` and `Sprint`.
* **FR-5.5:** Moving a task persists the stage change in SQLite; invalid stages are rejected.

### Module 6: Sprint Management
* **FR-6.1:** Sprints define Name (3–100 chars), Goal, Start Date, End Date, and Status (`Planned`, `Active`, `Completed`).
* **FR-6.2:** End date must not precede start date.
* **FR-6.3:** Sprints allow bulk backlog task allocation; tasks moved from Backlog transition to `To Do`.
* **FR-6.4:** Sprints calculate committed story points (`total_points`), completed points (`completed_points`), and progress percentage.
* **FR-6.5:** System tracks average velocity across completed sprints.

### Module 7: Software Risk Register
* **FR-7.1:** System shall assign sequential risk codes (`RSK-001`, `RSK-002`, etc.).
* **FR-7.2:** Risks define Title, Category (`Technical`, `Schedule`, `Resource`, `Operational`), Probability (1–5), Impact (1–5), Mitigation Strategy, Contingency Plan, and Status (`Identified`, `Open`, `Mitigated`, `Closed`).
* **FR-7.3:** System automatically calculates Risk Score:
  $$\text{Risk Score} = \text{Probability} \times \text{Impact} \quad (1 \le \text{Score} \le 25)$$
* **FR-7.4:** Automatic 4-tier severity levels: **Low** ($\le 6$), **Medium** ($7–12$), **High** ($13–19$), **Critical** ($\ge 20$).

### Module 8: Software Quality Assurance & Defect Tracking
* **FR-8.1:** System shall assign test case codes (`TC-001`, `TC-002`, etc.) linked to a `Requirement`.
* **FR-8.2:** Test cases define Preconditions, Test Steps, Expected Result, Actual Result, and Execution Status (`Untested`, `Passed`, `Failed`, `Blocked`).
* **FR-8.3 (Automated Defect Logging):** When a test execution is marked `Failed`, the engine automatically provisions a linked `Bug` (`BUG-XXX`) referencing the test case and requirement.
* **FR-8.4:** Bugs define Severity (`Trivial`, `Minor`, `Major`, `Blocker`), Priority (`Low`, `Medium`, `High`, `Critical`), and Status (`New`, `Assigned`, `In Progress`, `Resolved`, `Closed`).
* **FR-8.5:** Re-testing a resolved bug allows verification and prevents duplicate active defects.

### Module 9: Project Health Analytics Dashboard
* **FR-9.1:** System shall compute live database aggregations for authorized projects.
* **FR-9.2:** Displays 7 core KPI metrics: Total Projects, Requirements by MoSCoW, Tasks by Kanban Status, Sprint Velocity, Risk Severity Distribution, QA Pass Rate, and Open Defects by Severity.
* **FR-9.3:** Visualizes distributions using interactive Chart.js graphs.
* **FR-9.4:** Renders graceful empty-states when a user has no projects.

### Module 10: Requirements Traceability Matrix (RTM) & Defense Reports
* **FR-10.1:** System shall construct end-to-end traceability chains:
  $$\text{Requirement} \longrightarrow \text{Task} \longrightarrow \text{TestCase} \longrightarrow \text{Bug}$$
* **FR-10.2:** Automatically detects traceability gaps: *No Tasks Linked*, *No Tests Linked*, *Failed Test Execution*, *Unresolved Defect Active*.
* **FR-10.3:** Supports multi-criteria filtering by Project, Type, Priority, Status, and Gaps.
* **FR-10.4:** Generates RFC 4180 compliant CSV exports (`/reports/export-csv`).
* **FR-10.5:** Generates print-ready Academic Viva Defense reports (`/reports/print`) with examiner sign-off blocks.

---

## 4. Non-Functional Requirements (NFR)

| ID | Category | Specification |
|---|---|---|
| **NFR-1** | **Security** | CSRF tokens enforced on all state-changing forms; password hashes sanitized from all views; session cookies configured with `HttpOnly` and `SameSite=Lax`. |
| **NFR-2** | **Data Integrity** | SQLite foreign keys enforced via engine connection event (`PRAGMA foreign_keys=ON`); cascading deletes on parent projects. |
| **NFR-3** | **Performance** | Dashboard queries execute in under 100ms on SQLite; client pages load in under 1 second locally. |
| **NFR-4** | **Usability** | Responsive Bootstrap 5 layout optimized for desktops, tablets, and lab displays; distinct color-coded badges for priorities, stages, and risk levels. |
| **NFR-5** | **Reliability** | Database transactions use explicit commit and rollback handlers; unhandled errors trigger custom user-friendly error templates (400, 403, 404, 500). |
| **NFR-6** | **Maintainability** | Layered modular architecture utilizing Flask Application Factory and 9 decoupled Blueprint packages. |

---

## 5. Verification & Traceability Matrix

Every requirement in this specification maps directly to automated pytest test cases in the `tests/` directory:

| Specification Module | Primary Test File | Number of Test Cases |
|---|---|:---:|
| System Scaffolding & Factory | `tests/test_step1.py` | 6 |
| User Auth, RBAC & Session Security | `tests/test_step2.py` & `test_step2_security.py` | 29 |
| Projects & Team Management | `tests/test_step3.py` | 17 |
| Module 4: Requirements Engineering | `tests/test_requirements.py` | 13 |
| Module 5: Agile Kanban Board | `tests/test_tasks.py` | 13 |
| Module 6: Sprint Management | `tests/test_sprints.py` | 11 |
| Module 7: Risk Register | `tests/test_risks.py` | 15 |
| Module 8: QA & Bug Tracking | `tests/test_qa.py` | 16 |
| Module 9 & 10: Analytics & RTM Matrix | `tests/test_reports.py` | 16 |
| **Total Automated Verifications** | **10 Test Suites** | **136** |


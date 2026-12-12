# Database Schema Specification & Data Dictionary
## SE ProjectHub – Student Software Project Management System
**Document Identifier:** SE-PROJECTHUB-DB-V1.0  
**Database Engine:** SQLite 3  
**ORM Framework:** SQLAlchemy 2.0 / Flask-SQLAlchemy 3.1  
**Default Storage Location:** `instance/se_projecthub.db`  
**Status:** Implemented, Migrated & Verified  

---

## 1. Database Architecture & Integrity Configuration

SQLite disables foreign key enforcement by default for backwards compatibility. In **SE ProjectHub**, foreign keys are explicitly activated on every database connection via an Engine event listener in `app/__init__.py`:

```python
@event.listens_for(Engine, "connect")
def set_sqlite_foreign_keys(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()
```

---

## 2. Complete Data Dictionary

### 2.1 Table: `users`
Stores student developers, faculty project guides, and institutional administrators.

| Column | Data Type | Nullable | Key / Constraint | Description | Example |
|---|---|---|---|---|---|
| `id` | `INTEGER` | `NO` | `PRIMARY KEY AUTOINCREMENT` | Unique user identifier | `1` |
| `full_name` | `VARCHAR(100)` | `NO` | None | Full legal / academic name | `"Alice Student"` |
| `email` | `VARCHAR(120)` | `NO` | `UNIQUE INDEX` | Academic institutional email | `"alice@college.edu"` |
| `password_hash`| `VARCHAR(255)` | `NO` | None | Scrypt cryptographic hash | `"scrypt:32768:8:1$..."` |
| `role` | `VARCHAR(20)` | `NO` | Default `'student'` | System role: `'student'`, `'faculty'`, `'admin'` | `'student'` |
| `created_at` | `DATETIME` | `NO` | Default `UTC Now` | Account creation timestamp | `2026-02-01 10:00:00` |

---

### 2.2 Table: `projects`
Stores academic software engineering projects.

| Column | Data Type | Nullable | Key / Constraint | Description | Example |
|---|---|---|---|---|---|
| `id` | `INTEGER` | `NO` | `PRIMARY KEY AUTOINCREMENT` | Unique project identifier | `1` |
| `title` | `VARCHAR(150)` | `NO` | None (3–150 chars) | Project title | `"AI Automated Code Reviewer"` |
| `domain` | `VARCHAR(50)` | `NO` | None (2–50 chars) | Academic domain | `"AI/ML"` |
| `description` | `TEXT` | `YES` | None | Scope summary | `"Static analysis with LLMs"` |
| `objectives` | `TEXT` | `YES` | None | Formal project objectives | `"Demonstrate defect detection"` |
| `repo_url` | `VARCHAR(255)` | `YES` | None | Git repository link | `"https://github.com/..."` |
| `status` | `VARCHAR(30)` | `NO` | Default `'Planning'` | `'Planning'`, `'In Progress'`, `'Under Review'`, `'Completed'` | `'In Progress'` |
| `created_by` | `INTEGER` | `NO` | `FOREIGN KEY(users.id) ON DELETE CASCADE` | User ID of project owner | `1` |
| `start_date` | `DATE` | `YES` | None | Academic start date | `2026-01-15` |
| `end_date` | `DATE` | `YES` | None | Target defense date | `2026-05-30` |
| `created_at` | `DATETIME` | `NO` | Default `UTC Now` | Project creation timestamp | `2026-01-15 09:30:00` |

---

### 2.3 Table: `project_members`
Associates registered users with projects and assigns project-level roles.

| Column | Data Type | Nullable | Key / Constraint | Description | Example |
|---|---|---|---|---|---|
| `id` | `INTEGER` | `NO` | `PRIMARY KEY AUTOINCREMENT` | Association record ID | `1` |
| `project_id` | `INTEGER` | `NO` | `FOREIGN KEY(projects.id) ON DELETE CASCADE` | Associated project | `1` |
| `user_id` | `INTEGER` | `NO` | `FOREIGN KEY(users.id) ON DELETE CASCADE` | Assigned team member | `2` |
| `project_role` | `VARCHAR(30)` | `NO` | Default `'Developer'` | `'Team Lead'`, `'Developer'`, `'Tester'`, `'Faculty Guide'` | `'Developer'` |
| `joined_at` | `DATETIME` | `NO` | Default `UTC Now` | Allocation timestamp | `2026-01-16 11:00:00` |

* **Unique Composite Constraint:** `UNIQUE(project_id, user_id)` prevents duplicate memberships.

---

### 2.4 Table: `requirements`
Stores software requirements specifications adhering to IEEE 830 standards with MoSCoW prioritization.

| Column | Data Type | Nullable | Key / Constraint | Description | Example |
|---|---|---|---|---|---|
| `id` | `INTEGER` | `NO` | `PRIMARY KEY AUTOINCREMENT` | Requirement ID | `1` |
| `req_code` | `VARCHAR(20)` | `NO` | None | Human-readable requirement code | `"REQ-001"` |
| `project_id` | `INTEGER` | `NO` | `FOREIGN KEY(projects.id) ON DELETE CASCADE` | Parent project | `1` |
| `title` | `VARCHAR(150)` | `NO` | None (3–150 chars) | Specification title | `"User Authentication"` |
| `description` | `TEXT` | `NO` | None | Acceptance criteria | `"Shall authenticate via email"` |
| `category` | `VARCHAR(30)` | `NO` | Default `'Functional'` | `'Functional'`, `'Non-Functional'`, `'Constraint'` | `'Functional'` |
| `priority` | `VARCHAR(20)` | `NO` | Default `'Must Have'` | `'Must Have'`, `'Should Have'`, `'Could Have'`, `Won't Have` | `'Must Have'` |
| `status` | `VARCHAR(30)` | `NO` | Default `'Draft'` | `'Draft'`, `'Approved'`, `'In Progress'`, `'Implemented'`, `'Verified'` | `'Approved'` |
| `created_at` | `DATETIME` | `NO` | Default `UTC Now` | Timestamp | `2026-01-20 14:00:00` |

---

### 2.5 Table: `sprints`
Manages Agile time-boxed sprint iterations.

| Column | Data Type | Nullable | Key / Constraint | Description | Example |
|---|---|---|---|---|---|
| `id` | `INTEGER` | `NO` | `PRIMARY KEY AUTOINCREMENT` | Sprint ID | `1` |
| `project_id` | `INTEGER` | `NO` | `FOREIGN KEY(projects.id) ON DELETE CASCADE` | Parent project | `1` |
| `sprint_name` | `VARCHAR(100)` | `NO` | None (3–100 chars) | Sprint label | `"Sprint 1 - Core Services"` |
| `goal` | `TEXT` | `YES` | None | Sprint commitment goal | `"Implement login and auth"` |
| `start_date` | `DATE` | `NO` | None | Sprint cycle start | `2026-02-01` |
| `end_date` | `DATE` | `NO` | None | Sprint cycle end | `2026-02-14` |
| `status` | `VARCHAR(20)` | `NO` | Default `'Planned'` | `'Planned'`, `'Active'`, `'Completed'` | `'Active'` |
| `created_at` | `DATETIME` | `NO` | Default `UTC Now` | Creation timestamp | `2026-01-30 08:00:00` |

---

### 2.6 Table: `tasks`
Stores Agile Kanban task cards with Fibonacci story point estimations.

| Column | Data Type | Nullable | Key / Constraint | Description | Example |
|---|---|---|---|---|---|
| `id` | `INTEGER` | `NO` | `PRIMARY KEY AUTOINCREMENT` | Task ID | `1` |
| `task_code` | `VARCHAR(20)` | `NO` | None | Human-readable task code | `"TSK-001"` |
| `project_id` | `INTEGER` | `NO` | `FOREIGN KEY(projects.id) ON DELETE CASCADE` | Parent project | `1` |
| `sprint_id` | `INTEGER` | `YES` | `FOREIGN KEY(sprints.id) ON DELETE SET NULL` | Assigned sprint | `1` |
| `requirement_id`|`INTEGER`| `YES` | `FOREIGN KEY(requirements.id) ON DELETE SET NULL` | Parent requirement | `1` |
| `title` | `VARCHAR(150)` | `NO` | None (3–150 chars) | Task title | `"Build Login Form"` |
| `description` | `TEXT` | `YES` | None | Task technical details | `"Create HTML & POST route"` |
| `assigned_to` | `INTEGER` | `YES` | `FOREIGN KEY(users.id) ON DELETE SET NULL` | Assigned team member | `2` |
| `priority` | `VARCHAR(20)` | `NO` | Default `'Medium'` | `'Low'`, `'Medium'`, `'High'`, `'Critical'` | `'High'` |
| `story_points`| `INTEGER` | `NO` | Default `1` | Fibonacci: `1, 2, 3, 5, 8, 13` | `5` |
| `status` | `VARCHAR(30)` | `NO` | Default `'Backlog'` | `'Backlog'`, `'To Do'`, `'In Progress'`, `'In Review'`, `'Done'` | `'Done'` |
| `deadline` | `DATE` | `YES` | None | Target deadline | `2026-02-10` |
| `created_at` | `DATETIME` | `NO` | Default `UTC Now` | Creation timestamp | `2026-02-01 10:15:00` |

---

### 2.7 Table: `risks`
Maintains the proactive Software Engineering Risk Exposure Register.

| Column | Data Type | Nullable | Key / Constraint | Description | Example |
|---|---|---|---|---|---|
| `id` | `INTEGER` | `NO` | `PRIMARY KEY AUTOINCREMENT` | Risk ID | `1` |
| `risk_code` | `VARCHAR(20)` | `NO` | None | Human-readable code | `"RSK-001"` |
| `project_id` | `INTEGER` | `NO` | `FOREIGN KEY(projects.id) ON DELETE CASCADE` | Parent project | `1` |
| `title` | `VARCHAR(150)` | `NO` | None (3–150 chars) | Hazard summary | `"API Downtime"` |
| `description` | `TEXT` | `NO` | None | Detailed hazard cause | `"Third-party service failure"` |
| `category` | `VARCHAR(50)` | `NO` | Default `'Technical'` | `'Technical'`, `'Schedule'`, `'Resource'`, `'Operational'` | `'Technical'` |
| `probability` | `INTEGER` | `NO` | Default `3` (Scale 1–5) | Likelihood of occurrence | `4` |
| `impact` | `INTEGER` | `NO` | Default `3` (Scale 1–5) | Potential severity of damage | `5` |
| `risk_score` | `INTEGER` | `NO` | Computed $P \times I$ | Mathematical exposure score (1–25) | `20` |
| `mitigation` | `TEXT` | `NO` | None | Preventative action plan | `"Implement circuit breakers"` |
| `contingency` | `TEXT` | `YES` | None | Fallback plan if risk occurs | `"Switch to offline cache"` |
| `owner_id` | `INTEGER` | `YES` | `FOREIGN KEY(users.id) ON DELETE SET NULL` | Risk custodian | `1` |
| `status` | `VARCHAR(30)` | `NO` | Default `'Identified'` | `'Identified'`, `'Open'`, `'Mitigated'`, `'Closed'` | `'Identified'` |
| `created_at` | `DATETIME` | `NO` | Default `UTC Now` | Creation timestamp | `2026-02-02 11:30:00` |

---

### 2.8 Table: `test_cases`
Maintains formal QA test suites, execution states, and verification results.

| Column | Data Type | Nullable | Key / Constraint | Description | Example |
|---|---|---|---|---|---|
| `id` | `INTEGER` | `NO` | `PRIMARY KEY AUTOINCREMENT` | Test Case ID | `1` |
| `tc_code` | `VARCHAR(20)` | `NO` | None | Human-readable code | `"TC-001"` |
| `project_id` | `INTEGER` | `NO` | `FOREIGN KEY(projects.id) ON DELETE CASCADE` | Parent project | `1` |
| `requirement_id`|`INTEGER`| `YES` | `FOREIGN KEY(requirements.id) ON DELETE SET NULL` | Verified requirement | `1` |
| `title` | `VARCHAR(150)` | `NO` | None (3–150 chars) | Test case title | `"Verify valid login"` |
| `pre_conditions`| `TEXT` | `YES` | None | Setup preconditions | `"User account exists"` |
| `test_steps` | `TEXT` | `NO` | None | Sequential execution steps | `"1. Open login\n2. Submit"` |
| `expected_result`|`TEXT` | `NO` | None | Expected behavior | `"Redirect to dashboard"` |
| `actual_result`| `TEXT` | `YES` | None | Recorded execution output | `"Login successful (Passed)"`|
| `status` | `VARCHAR(20)` | `NO` | Default `'Untested'` | `'Untested'`, `'Passed'`, `'Failed'`, `'Blocked'` | `'Passed'` |
| `executed_by` | `INTEGER` | `YES` | `FOREIGN KEY(users.id) ON DELETE SET NULL` | Tester user ID | `2` |
| `executed_at` | `DATETIME` | `YES` | None | Execution timestamp | `2026-02-05 16:45:00` |
| `created_at` | `DATETIME` | `NO` | Default `UTC Now` | Creation timestamp | `2026-02-03 09:00:00` |

---

### 2.9 Table: `bugs`
Stores software defect life cycles linked to test executions and requirements.

| Column | Data Type | Nullable | Key / Constraint | Description | Example |
|---|---|---|---|---|---|
| `id` | `INTEGER` | `NO` | `PRIMARY KEY AUTOINCREMENT` | Bug defect ID | `1` |
| `bug_code` | `VARCHAR(20)` | `NO` | None | Human-readable defect code | `"BUG-001"` |
| `project_id` | `INTEGER` | `NO` | `FOREIGN KEY(projects.id) ON DELETE CASCADE` | Parent project | `1` |
| `test_case_id` | `INTEGER` | `YES` | `FOREIGN KEY(test_cases.id) ON DELETE SET NULL` | Triggering test case | `1` |
| `task_id` | `INTEGER` | `YES` | `FOREIGN KEY(tasks.id) ON DELETE SET NULL` | Associated task | `1` |
| `requirement_id`|`INTEGER`| `YES` | `FOREIGN KEY(requirements.id) ON DELETE SET NULL` | Originating requirement | `1` |
| `title` | `VARCHAR(150)` | `NO` | None (3–150 chars) | Defect summary | `"500 error on submit"` |
| `description` | `TEXT` | `NO` | None | Reproduction details | `"Traceback details..."` |
| `severity` | `VARCHAR(20)` | `NO` | Default `'Major'` | `'Trivial'`, `'Minor'`, `'Major'`, `'Blocker'` | `'Major'` |
| `priority` | `VARCHAR(20)` | `NO` | Default `'Medium'` | `'Low'`, `'Medium'`, `'High'`, `'Critical'` | `'High'` |
| `status` | `VARCHAR(30)` | `NO` | Default `'New'` | `'New'`, `'Assigned'`, `'In Progress'`, `'Resolved'`, `'Closed'` | `'Resolved'` |
| `reported_by` | `INTEGER` | `YES` | `FOREIGN KEY(users.id) ON DELETE SET NULL` | Reporter user ID | `2` |
| `assigned_to` | `INTEGER` | `YES` | `FOREIGN KEY(users.id) ON DELETE SET NULL` | Developer fixing bug | `1` |
| `created_at` | `DATETIME` | `NO` | Default `UTC Now` | Defect creation timestamp | `2026-02-05 17:00:00` |

---

## 3. Referential Integrity Cascade Graph

```mermaid
graph TD
    User([User])
    Project([Project])
    ProjectMember([ProjectMember])
    Requirement([Requirement])
    Sprint([Sprint])
    Task([Task])
    Risk([Risk])
    TestCase([TestCase])
    Bug([Bug])

    User --> |CASCADE DELETE| Project
    User --> |CASCADE DELETE| ProjectMember
    User -.-> |SET NULL| Task
    User -.-> |SET NULL| Risk
    User -.-> |SET NULL| TestCase
    User -.-> |SET NULL| Bug

    Project --> |CASCADE DELETE| ProjectMember
    Project --> |CASCADE DELETE| Requirement
    Project --> |CASCADE DELETE| Sprint
    Project --> |CASCADE DELETE| Task
    Project --> |CASCADE DELETE| Risk
    Project --> |CASCADE DELETE| TestCase
    Project --> |CASCADE DELETE| Bug

    Requirement -.-> |SET NULL| Task
    Requirement -.-> |SET NULL| TestCase
    Requirement -.-> |SET NULL| Bug

    Sprint -.-> |SET NULL| Task
    TestCase -.-> |SET NULL| Bug
    Task -.-> |SET NULL| Bug
```

---

## 4. Database Migration Management

The database schema is upgraded via the idempotent migration utility [migrate_db.py](file:///c:/Users/singh/Desktop/SE_ProjectHub/migrate_db.py):
* Inspects `PRAGMA table_info` for all tables.
* Executes safe `ALTER TABLE ... ADD COLUMN` statements for missing fields.
* Preserves existing rows, foreign keys, and indexes.
* Command-line invocation:
  ```bash
  python migrate_db.py
  # OR
  flask migrate-db
  ```


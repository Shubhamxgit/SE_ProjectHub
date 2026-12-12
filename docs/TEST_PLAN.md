# Software Test Plan (STP) & Test Case Documentation
**SE ProjectHub — Student Software Project Management System**  
**Document Identifier:** `STP-SE-PROJECTHUB-V1.0`  
**Standard Compliance:** IEEE 829 Standard for Software Test Documentation

---

## 1. Introduction & Objectives

### 1.1 Purpose
This Software Test Plan (STP) outlines the complete verification and validation strategy for **SE ProjectHub**. It establishes the methodologies, tools, environments, security controls, and specific automated test suites utilized to ensure that the platform operates with strict correctness, role-based security, relational integrity, and robust software engineering standards.

### 1.2 Test Objectives
- Verify all 10 core modules across Steps 1 through 5.
- Validate Role-Based Access Control (RBAC) ensuring student project boundaries are inviolable.
- Guarantee CSRF defense, password encryption safety, and SQL injection resilience.
- Verify the mathematical correctness of project analytics, sprint velocity, and risk scoring.
- Ensure 100% test pass rate across the automated test harness.

---

## 2. Test Strategy & Architecture

### 2.1 Test Levels & Framework
```mermaid
flowchart TD
    subgraph Test_Levels["Testing Levels"]
        Unit["Unit Testing: Model validation, password hashing, velocity & risk calculations"]
        Integration["Integration Testing: Blueprints, Multi-table queries, Cascade deletions"]
        Security["Security Testing: CSRF enforcement, RBAC boundaries, XSS escaping"]
        System["System Testing: Full SDLC workflows (Req -> Task -> Test -> Bug -> RTM)"]
    end
    
    subgraph Harness["Test Execution Infrastructure"]
        Pytest["pytest Test Runner"]
        Fixtures["conftest.py Fixture Engine"]
        MemoryDB[("SQLite In-Memory Database (sqlite:///:memory:)")]
        TestClient["Flask Test Client (Session & CSRF mocking)"]
    end

    Test_Levels --> Pytest
    Pytest --> Fixtures
    Fixtures --> MemoryDB
    Fixtures --> TestClient
```

### 2.2 Test Isolation & Database Fixture Strategy
Every test execution is completely isolated from production and local files:
- **Zero Disk Mutation:** All tests utilize an isolated in-memory SQLite database (`sqlite:///:memory:`).
- **Foreign Key Enforcement:** Foreign keys are explicitly enabled (`PRAGMA foreign_keys = ON`) in SQLite fixtures to detect broken cascades and orphaned records.
- **Transactional Cleanliness:** Tables are dropped and recreated (`db.create_all()` / `db.drop_all()`) between test classes or transactions to eliminate state leakage.

---

## 3. Test Suite Inventory & Coverage Breakdown

The automated test suite consists of **136 tests** distributed across 10 specialized test modules:

| Test File | Focus Module | Test Count | Key Features Verified |
| :--- | :--- | :---: | :--- |
| `tests/test_step1.py` | Core Foundation & Models | 8 | Application factory, config loading, DB tables initialization, base route |
| `tests/test_step2.py` | Authentication & User Management | 12 | Registration, login, logout, password hashing, profile updates |
| `tests/test_step2_security.py` | Security & Hardening | 14 | CSRF token validation, unauthorized access, session tampering, SQL injection safety |
| `tests/test_step3.py` | Projects & Team Membership | 18 | Project creation, member addition, role management (Owner/Member/Viewer), 403 checks |
| `tests/test_requirements.py` | Requirements Engineering | 14 | MoSCoW prioritization, functional/non-functional types, unique IDs, RBAC protection |
| `tests/test_tasks.py` | Agile Kanban System | 16 | Task states (todo $\to$ done), story points, member assignment, project isolation |
| `tests/test_sprints.py` | Sprint Lifecycle & Velocity | 14 | Date validations, active sprint tracking, completed points, velocity calculation |
| `tests/test_risks.py` | Risk Management Matrix | 12 | Probability $\times$ Impact formula, severity classification, mitigation workflows |
| `tests/test_qa.py` | Testing & Defect Tracking | 16 | Test execution (Pass/Fail), auto-bug logging on failure, bug resolution states |
| `tests/test_reports.py` | Analytics & RTM Matrix | 12 | Metrics aggregation, RTM forward/backward links, gap detection, CSV/Print export |
| **Total** | **Comprehensive Platform** | **136** | **100% Passing Automated Tests** |

---

## 4. Detailed Test Case Specifications

### 4.1 Module 1 & 2: Core Foundation & Authentication (`test_step1.py`, `test_step2.py`)
- **TC-CORE-001:** Verify Flask application factory correctly loads `TestingConfig`.
- **TC-CORE-002:** Verify in-memory database tables creation with all constraints.
- **TC-AUTH-001:** User registration with valid email, strong password, and full name.
- **TC-AUTH-002:** Reject registration with duplicate email address.
- **TC-AUTH-003:** Password verification via Werkzeug `generate_password_hash` & `check_password_hash`.
- **TC-AUTH-004:** Successful login sets session identity; unauthenticated user redirected.
- **TC-AUTH-005:** Logout clears active user session.

### 4.2 Module 2 (Security): Security Hardening (`test_step2_security.py`)
- **TC-SEC-001:** Enforce CSRF token requirement on state-changing POST requests.
- **TC-SEC-002:** Rejection of forged or expired CSRF tokens with HTTP 400.
- **TC-SEC-003:** SQL injection resilience testing on login input parameters.
- **TC-SEC-004:** XSS sanitization in profile and user input fields.
- **TC-SEC-005:** Privilege escalation prevention (student attempting faculty/admin actions).

### 4.3 Module 3: Project Management & RBAC (`test_step3.py`)
- **TC-PROJ-001:** Create new project with auto-assignment of creator as `owner`.
- **TC-PROJ-002:** Add team members with roles (`member`, `viewer`).
- **TC-PROJ-003:** Verify `is_member` and role-based permissions helper functions.
- **TC-PROJ-004:** Non-member student receives HTTP 403 Forbidden when attempting access.
- **TC-PROJ-005:** Faculty role can inspect all projects across the platform for evaluation.

### 4.4 Module 4: Requirements Engineering (`test_requirements.py`)
- **TC-REQ-001:** Create requirement with valid `req_id` format (e.g., `REQ-001`).
- **TC-REQ-002:** Enforce unique `req_id` per project.
- **TC-REQ-003:** Validate MoSCoW priorities (`Must`, `Should`, `Could`, `Won't`).
- **TC-REQ-004:** Categorize requirements into `Functional` and `Non-Functional`.
- **TC-REQ-005:** Update requirement description and priority; verify cascade stability.

### 4.5 Module 5: Agile Kanban & Task Management (`test_tasks.py`)
- **TC-TASK-001:** Create task linked to requirement with story points.
- **TC-TASK-002:** Transition task through Kanban states (`todo` $\to$ `in_progress` $\to$ `review` $\to$ `done`).
- **TC-TASK-003:** Assign task to valid project member; reject assignment to non-member.
- **TC-TASK-004:** Verify project isolation: user cannot attach task to foreign project.

### 4.6 Module 6: Sprint Lifecycle & Metrics (`test_sprints.py`)
- **TC-SPRINT-001:** Create sprint with valid start date and end date.
- **TC-SPRINT-002:** Reject sprint creation when `end_date <= start_date`.
- **TC-SPRINT-003:** Assign multiple Kanban tasks to active sprint.
- **TC-SPRINT-004:** Compute completed story points dynamically based on tasks marked `done`.
- **TC-SPRINT-005:** Calculate sprint velocity across completed sprint iterations.

### 4.7 Module 7: Risk Management Matrix (`test_risks.py`)
- **TC-RISK-001:** Create risk with probability (1–5) and impact (1–5).
- **TC-RISK-002:** Verify risk score calculation: $\text{Score} = \text{Probability} \times \text{Impact}$.
- **TC-RISK-003:** Verify severity mapping:
  - Low: $1 - 6$
  - Medium: $7 - 14$
  - High: $15 - 19$
  - Critical: $20 - 25$
- **TC-RISK-004:** Update mitigation strategy and status (`identified`, `mitigated`, `occurred`, `closed`).

### 4.8 Module 8: QA Test Cases & Bug Tracking (`test_qa.py`)
- **TC-QA-001:** Author test case with steps, expected result, and linked requirement.
- **TC-QA-002:** Execute test case with status `Passed` updating `last_status`.
- **TC-QA-003:** Execute test case with status `Failed` triggers automatic bug creation.
- **TC-QA-004:** Verify auto-generated bug retains test case ID and requirement link.
- **TC-QA-005:** Defect lifecycle transitions (`open` $\to$ `in_progress` $\to$ `resolved` $\to$ `closed`).

### 4.9 Module 9: Analytics & RTM Matrix (`test_reports.py`)
- **TC-REP-001:** Aggregate dashboard metrics (total requirements, tasks, test status, open bugs).
- **TC-REP-002:** Traceability Matrix data binding: Requirement $\to$ Tasks $\to$ Tests $\to$ Bugs.
- **TC-REP-003:** Traceability gap detection (flagging missing tasks or missing tests).
- **TC-REP-004:** Export RTM to CSV and verify correct column formatting and data records.
- **TC-REP-005:** Render printable RTM report view ensuring complete data availability.

---

## 5. Test Execution & Verification Protocol

### 5.1 Running the Test Suite
The entire test suite can be executed via terminal command:
```powershell
# Run all 136 tests quietly
pytest -q

# Run with verbose output showing all test case names
pytest -v

# Run a specific module test suite
pytest tests/test_reports.py -v
```

### 5.2 Pass/Fail Criteria
- **100% Pass Threshold:** No failing tests, unhandled exceptions, or database integrity errors permitted.
- **Zero Regression:** All previous milestone tests must continue to pass when new modules are registered.
- **Clean Teardown:** In-memory databases must cleanly dispose after execution.


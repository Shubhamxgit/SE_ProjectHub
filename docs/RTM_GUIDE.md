# Requirements Traceability Matrix (RTM) Guide
**SE ProjectHub — Student Software Project Management System**  
**Module:** Requirements Engineering & Quality Assurance (`app/blueprints/reports`)

---

## 1. Introduction and Academic Rationale

### 1.1 What is a Requirements Traceability Matrix (RTM)?
A **Requirements Traceability Matrix (RTM)** is a formal engineering document and verification framework that maps and traces user requirements with corresponding work items, test artifacts, and recorded defects throughout the software development life cycle (SDLC).

In **SE ProjectHub**, the RTM provides bi-directional visibility across four core engineering pillars:
$$\text{Requirement} \longleftrightarrow \text{Kanban Task (Development)} \longleftrightarrow \text{Test Case (Verification)} \longleftrightarrow \text{Bug (Defect Analysis)}$$

### 1.2 Significance in Software Engineering Education & Auditing
- **Completeness Verification:** Guarantees that every approved requirement has corresponding implementation tasks and verification test cases (no orphan requirements).
- **Scope Creep Prevention:** Identifies unauthorized code tasks that do not originate from an approved requirement.
- **Change Impact Analysis:** When a requirement changes, teams can immediately identify every linked task, test script, and bug that requires re-assessment.
- **Academic Evaluation & Viva Defense:** Provides instructors with an objective, data-backed assessment of whether a student team systematically validated their promised scope.

---

## 2. Traceability Architecture in SE ProjectHub

### 2.1 Forward Traceability
Forward traceability tracks a requirement forward into design, implementation, and testing:
1. **Requirement Defined:** User specifies a requirement (e.g., `REQ-001: JWT User Authentication`, MoSCoW: `Must Have`).
2. **Tasks Implemented:** Tasks are linked via `Task.requirement_id = Requirement.id` (e.g., `Implement Auth Blueprint`, `Add Session Cookie Encryption`).
3. **Test Cases Authored:** Test cases are linked via `TestCase.requirement_id = Requirement.id` (e.g., `TC-001: Test Valid Login`, `TC-002: Test SQL Injection on Login Form`).
4. **Verification Executed:** Test runs record `last_status` as `Passed` or `Failed`.
5. **Defect Tracking:** If a test fails, a linked defect is logged with `Bug.requirement_id = Requirement.id` and `Bug.test_case_id = TestCase.id`.

```mermaid
flowchart LR
    REQ["Requirement (REQ-xxx)"] -->|"1 : N"| TASK["Kanban Task (Work Item)"]
    REQ -->|"1 : N"| TC["QA Test Case (Verification)"]
    TC -->|"Execution Failure"| BUG["Bug Report (Defect)"]
    REQ -.->|"Direct Association"| BUG
```

### 2.2 Backward (Reverse) Traceability
Backward traceability tracks a defect or test failure back to its source requirement:
- When a bug `BUG-004: Password hash exposure` is reported during QA, backward traceability immediately exposes that `REQ-001` has active defects.
- Evaluators can determine whether defects stem from ambiguous requirements, incomplete task implementation, or inadequate test case design.

---

## 3. Data Model & Relationship Mapping

The RTM is dynamically computed using the relational foreign keys defined in `app/models.py`:

| Source Entity | Target Entity | Foreign Key Field | Cascade Policy | Integrity Rule |
| :--- | :--- | :--- | :--- | :--- |
| `Requirement` | `Task` | `Task.requirement_id` | `SET NULL` on delete | Prevents task deletion if requirement is deleted |
| `Requirement` | `TestCase` | `TestCase.requirement_id` | `SET NULL` on delete | Preserves test execution history |
| `Requirement` | `Bug` | `Bug.requirement_id` | `SET NULL` on delete | Preserves defect audit log |
| `TestCase` | `Bug` | `Bug.test_case_id` | `SET NULL` on delete | Preserves automated bug linkage |

### Relational Schema Diagram
```mermaid
erDiagram
    REQUIREMENT ||--o{ TASK : "implements"
    REQUIREMENT ||--o{ TEST_CASE : "verifies"
    REQUIREMENT ||--o{ BUG : "tracks defects"
    TEST_CASE ||--o{ BUG : "produces on failure"

    REQUIREMENT {
        int id PK
        int project_id FK
        string req_id "e.g. REQ-001"
        string title
        string req_type "Functional / Non-Functional"
        string priority "Must, Should, Could, Won't"
        string status "Draft, Approved, In Progress, Done"
    }

    TASK {
        int id PK
        int project_id FK
        int requirement_id FK
        string title
        string status "todo, in_progress, review, done"
        int story_points
    }

    TEST_CASE {
        int id PK
        int project_id FK
        int requirement_id FK
        string test_id "e.g. TC-001"
        string title
        string last_status "Not Run, Passed, Failed"
    }

    BUG {
        int id PK
        int project_id FK
        int requirement_id FK
        int test_case_id FK
        string bug_id "e.g. BUG-001"
        string title
        string severity "Critical, High, Medium, Low"
        string status "open, in_progress, resolved, closed"
    }
```

---

## 4. Gap Analysis & Traceability Health Indicators

In `app/blueprints/reports/routes.py`, SE ProjectHub performs automated rule-based evaluation of every requirement's traceability state:

### 4.1 Traceability Gap Detection Rules

| Gap Condition | Trigger Logic | Severity / Warning | Suggested Remediation |
| :--- | :--- | :--- | :--- |
| **No Tasks Linked** | `len(tasks) == 0` | 🟡 High Warning | Requirement is unimplemented. Create Kanban tasks. |
| **No Tests Linked** | `len(test_cases) == 0` | 🟠 Critical Risk | Requirement is unverified. Create QA test cases. |
| **Failed Test Execution** | Any linked `TestCase.last_status == 'Failed'` | 🔴 Immediate Failure | Code fails verification. Fix code or update test. |
| **Active Open Bugs** | Linked `Bug.status in ['open', 'in_progress']` | 🔴 Defect Blocker | Requirement has open defects. Resolve before closing. |
| **Incomplete Tasks** | Any linked `Task.status != 'done'` | 🔵 In Progress | Development work remains incomplete. |

### 4.2 Comprehensive Traceability Status

A requirement is classified into one of the following overall health states:

```mermaid
flowchart TD
    Start([Evaluate Requirement]) --> CheckTasks{Tasks Linked?}
    CheckTasks -- No --> Gap1["Traceability Gap: Unimplemented (No Tasks)"]
    CheckTasks -- Yes --> CheckTests{Test Cases Linked?}
    
    CheckTests -- No --> Gap2["Traceability Gap: Unverified (No Tests)"]
    CheckTests -- Yes --> CheckFailures{Any Failed Tests?}
    
    CheckFailures -- Yes --> Gap3["Traceability Gap: Verification Failed"]
    CheckFailures -- No --> CheckBugs{Any Open Bugs?}
    
    CheckBugs -- Yes --> Gap4["Traceability Gap: Active Defects"]
    CheckBugs -- No --> CheckCompletion{All Tasks Done & All Tests Passed?}
    
    CheckCompletion -- Yes --> HealthDone["Fully Verified & Closed (100% Traceable)"]
    CheckCompletion -- No --> HealthProg["In Progress (Partially Traceable)"]
```

---

## 5. User Interface & Reporting Features

### 5.1 Interactive RTM Matrix View (`/projects/<id>/reports/rtm`)
The interactive view presents:
- **Summary Metrics Cards:**
  - Total Requirements count
  - Traceability Coverage percentage ($\frac{\text{Requirements with Tasks and Tests}}{\text{Total Requirements}} \times 100$)
  - Requirements with Testing Gaps
  - Requirements with Active Bugs
- **Data Matrix Table:**
  - Column 1: Requirement ID, Title, Type, and MoSCoW Badge
  - Column 2: Linked Tasks (with Kanban status pill and story points)
  - Column 3: Linked Test Cases (with Pass/Fail/Not Run badge)
  - Column 4: Linked Bugs (with severity badge and resolution status)
  - Column 5: Traceability Health Status Badge

### 5.2 Dynamic Filtering Controls
Users can filter the matrix by:
- **Type:** All, Functional, Non-Functional
- **MoSCoW Priority:** All, Must Have, Should Have, Could Have, Won't Have
- **Requirement Status:** Draft, Approved, In Progress, Done
- **Traceability Gap Filter:** All, Missing Tasks, Missing Tests, Has Open Bugs, Fully Traced

### 5.3 Export & Printable Views
1. **CSV Export (`/projects/<id>/reports/rtm/export`):**
   - Downloads a structured `.csv` file.
   - Headers: `Req ID, Title, Type, MoSCoW Priority, Status, Linked Tasks, Linked Tests, Linked Bugs, Traceability Health`.
   - Formatted for automated grading scripts, Excel pivot tables, and documentation archives.
2. **Print/PDF View (`/projects/<id>/reports/rtm/print`):**
   - Clean, printer-friendly CSS stylesheet (`@media print`).
   - Hides navigation bars, buttons, and sidebars.
   - Adds academic header with project name, generated date, author, and signature block for faculty grading.

---

## 6. Academic Assessment Checklist for Instructors

When grading a project submission using SE ProjectHub's RTM:
1. **Scope Verification:** Check that all `Must Have` requirements have at least one completed Task.
2. **Test Rigor:** Check that every functional requirement has at least one associated passing test case.
3. **Defect Management:** Inspect whether any requirements reached `Done` status while still having unresolved bugs.
4. **Traceability Completeness:** A capstone-grade project should achieve $\ge 90\%$ Traceability Coverage.


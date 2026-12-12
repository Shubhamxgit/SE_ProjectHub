# SE ProjectHub – Data Architecture & Entity-Relationship Specification

## 1. Overview
SE ProjectHub follows the 3-Tier Layered Model-View-Controller (MVC) architectural pattern. The data persistence layer is powered by **Flask-SQLAlchemy** on an **SQLite** database with explicit foreign key constraint enforcement via an Engine connection listener (`PRAGMA foreign_keys=ON`).

---

## 2. Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    User ||--o{ Project : "creates"
    User ||--o{ ProjectMember : "participates_in"
    User ||--o{ Task : "assigned_to"
    User ||--o{ Risk : "owns"
    User ||--o{ TestCase : "executes"
    User ||--o{ Bug : "reports / assigned"

    Project ||--o{ ProjectMember : "has"
    Project ||--o{ Requirement : "defines"
    Project ||--o{ Sprint : "plans"
    Project ||--o{ Task : "tracks"
    Project ||--o{ Risk : "monitors"
    Project ||--o{ TestCase : "verifies"
    Project ||--o{ Bug : "logs"

    Requirement ||--o{ Task : "breaks_down_into"
    Requirement ||--o{ TestCase : "verified_by"
    Requirement ||--o{ Bug : "affected_by"

    Sprint ||--o{ Task : "commits"

    TestCase ||--o{ Bug : "triggers_on_failure"
    Task ||--o{ Bug : "associated_with"

    User {
        int id PK
        string full_name
        string email UK
        string password_hash
        string role "student | faculty | admin"
        datetime created_at
    }

    Project {
        int id PK
        string title
        string domain
        text description
        text objectives
        string repo_url
        string status "Planning | In Progress | Under Review | Completed"
        int created_by FK
        date start_date
        date end_date
        datetime created_at
    }

    ProjectMember {
        int id PK
        int project_id FK
        int user_id FK
        string project_role "Team Lead | Developer | Tester | Faculty Guide"
        datetime joined_at
    }

    Requirement {
        int id PK
        string req_code UK "REQ-001"
        int project_id FK
        string title
        text description
        string category "Functional | Non-Functional | Constraint"
        string priority "Must Have | Should Have | Could Have | Won't Have"
        string status "Draft | Approved | In Progress | Implemented | Verified"
        datetime created_at
    }

    Sprint {
        int id PK
        int project_id FK
        string sprint_name
        text goal
        date start_date
        date end_date
        string status "Planned | Active | Completed"
        datetime created_at
    }

    Task {
        int id PK
        string task_code UK "TSK-001"
        int project_id FK
        int sprint_id FK "nullable"
        int requirement_id FK "nullable"
        string title
        text description
        int assigned_to FK "nullable"
        string priority "Low | Medium | High | Critical"
        int story_points "1, 2, 3, 5, 8, 13"
        string status "Backlog | To Do | In Progress | In Review | Done"
        date deadline
        datetime created_at
    }

    Risk {
        int id PK
        string risk_code UK "RSK-001"
        int project_id FK
        string title
        text description
        string category "Technical | Schedule | Resource | Operational"
        int probability "1-5"
        int impact "1-5"
        int risk_score "1-25 (P x I)"
        text mitigation
        text contingency
        int owner_id FK "nullable"
        string status "Identified | Open | Mitigated | Closed"
        datetime created_at
    }

    TestCase {
        int id PK
        string tc_code UK "TC-001"
        int project_id FK
        int requirement_id FK "nullable"
        string title
        text pre_conditions
        text test_steps
        text expected_result
        text actual_result
        string status "Untested | Passed | Failed | Blocked"
        int executed_by FK "nullable"
        datetime executed_at
        datetime created_at
    }

    Bug {
        int id PK
        string bug_code UK "BUG-001"
        int project_id FK
        int test_case_id FK "nullable"
        int task_id FK "nullable"
        int requirement_id FK "nullable"
        string title
        text description
        string severity "Trivial | Minor | Major | Blocker"
        string priority "Low | Medium | High | Critical"
        string status "New | Assigned | In Progress | Resolved | Closed"
        int reported_by FK "nullable"
        int assigned_to FK "nullable"
        datetime created_at
    }
```

---

## 3. End-to-End Requirements Traceability Matrix (RTM) Chain

```
Requirement (SRS) ──────> Task (Agile Kanban)
       │                         │
       ▼                         ▼
  Test Case (QA)  ───────────>  Bug (Defect)
```

1. **Forward Traceability:** Ensures that every functional specification (`Requirement`) is decomposed into concrete development cards (`Task`) and verified through formal test scripts (`TestCase`).
2. **Backward Traceability:** Ensures that discovered software defects (`Bug`) and implementation tasks point directly back to their originating IEEE 830 specification.
3. **Automated Defect Logging:** When a `TestCase` execution status is marked as `Failed`, the QA engine automatically provisions a linked `Bug` report referencing `test_case_id` and `requirement_id`.

---

## 4. Referential Integrity Policies

| Relationship | Cascade Policy | Rationalization |
|---|---|---|
| Project &rarr; Requirements, Tasks, Sprints, Risks, TestCases, Bugs, Members | `CASCADE DELETE` | Deleting an academic project cleans up all child SDLC artifacts to prevent orphan records. |
| User &rarr; Project (creator) | `CASCADE DELETE` | If project owner account is purged, associated personal projects are removed safely. |
| Requirement &rarr; Task, TestCase, Bug | `SET NULL` | If a requirement is revised or re-scoped, development work items and defects are retained with null link for historical audit. |
| Sprint &rarr; Task | `SET NULL` | Deleting or closing a sprint returns assigned tasks back to the project Backlog. |
| TestCase &rarr; Bug | `SET NULL` | Defect history is preserved even if test scripts are updated. |


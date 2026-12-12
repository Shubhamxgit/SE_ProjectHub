# UML Diagrams Specification
## SE ProjectHub – Student Software Project Management System
**Document Identifier:** SE-PROJECTHUB-UML-V1.0  
**Diagram Notation:** Unified Modeling Language (UML 2.5) via Mermaid  
**Academic Year:** 2026  
**Status:** Implemented & Verified  

---

## 1. UML Use Case Diagram

The use case diagram illustrates the interactions between the system's four primary actors (**Student Developer**, **Team Lead**, **Faculty Project Guide**, and **System Administrator**) and the core functional modules.

```mermaid
graph LR
    actorStudent["Student Developer / Tester"]
    actorLead["Student Team Lead"]
    actorFaculty["Faculty Project Guide"]
    actorAdmin["System Administrator"]

    subgraph AuthSubsystem ["1. Authentication & Governance"]
        UC_Reg["Register Student Account"]
        UC_Login["Sign In / Authenticate"]
        UC_ProvFac["Provision Faculty Account"]
    end

    subgraph ProjectSubsystem ["2. Projects & Team Management"]
        UC_CreateProj["Create Project"]
        UC_ManageTeam["Add/Remove Team Members"]
        UC_EditProj["Edit Project Metadata"]
        UC_DeleteProj["Delete Project (Owner Only)"]
    end

    subgraph SDLCSubsystem ["3. SDLC Workflows"]
        UC_Req["Catalog Requirements (MoSCoW)"]
        UC_Kanban["Move Tasks on Kanban Board"]
        UC_Sprint["Plan Sprints & Allocate Tasks"]
        UC_Risk["Log Project Risks & Mitigations"]
        UC_QA["Execute Test Cases"]
        UC_AutoBug["Auto-Log Linked Defect on Failure"]
    end

    subgraph ReportingSubsystem ["4. Analytics & RTM"]
        UC_Dash["View Live Analytics Dashboard"]
        UC_RTM["Inspect Requirements Traceability Matrix"]
        UC_ExportCSV["Export RTM as CSV"]
        UC_PrintViva["Generate Printable Viva Defense Report"]
    end

    actorStudent --> UC_Reg
    actorStudent --> UC_Login
    actorStudent --> UC_Kanban
    actorStudent --> UC_QA
    actorStudent --> UC_RTM

    actorLead -- "|specializes|" --> actorStudent
    actorLead --> UC_CreateProj
    actorLead --> UC_ManageTeam
    actorLead --> UC_EditProj
    actorLead --> UC_DeleteProj
    actorLead --> UC_Req
    actorLead --> UC_Sprint
    actorLead --> UC_Risk
    actorLead --> UC_ExportCSV
    actorLead --> UC_PrintViva

    actorFaculty --> UC_Login
    actorFaculty --> UC_Dash
    actorFaculty --> UC_RTM
    actorFaculty --> UC_PrintViva

    actorAdmin --> UC_Login
    actorAdmin --> UC_ProvFac
    actorAdmin --> UC_Dash
    actorAdmin --> UC_RTM
```

---

## 2. UML Class Diagram

The class diagram models the exact SQLAlchemy Object-Relational Mapping (ORM) classes in `app/models.py`, capturing attributes, types, visibility, methods, and multiplicities.

```mermaid
classDiagram
    class User {
        +int id
        +string full_name
        +string email
        +string password_hash
        +string role
        +datetime created_at
        +set_password(password: str) void
        +check_password(password: str) bool
        +is_faculty() bool
        +is_student() bool
        +is_admin() bool
        +to_dict() dict
    }

    class Project {
        +int id
        +string title
        +string domain
        +text description
        +text objectives
        +string repo_url
        +string status
        +int created_by
        +date start_date
        +date end_date
        +datetime created_at
        +is_owner(user_id: int) bool
        +is_lead(user_id: int) bool
        +is_member(user_id: int) bool
        +get_member_role(user_id: int) str
        +can_manage_team(user_id: int) bool
        +can_edit(user_id: int) bool
        +can_delete(user_id: int) bool
    }

    class ProjectMember {
        +int id
        +int project_id
        +int user_id
        +string project_role
        +datetime joined_at
    }

    class Requirement {
        +int id
        +string req_code
        +int project_id
        +string title
        +text description
        +string category
        +string priority
        +string status
        +datetime created_at
    }

    class Sprint {
        +int id
        +int project_id
        +string sprint_name
        +text goal
        +date start_date
        +date end_date
        +string status
        +datetime created_at
        +total_points : int
        +completed_points : int
        +progress_percentage : int
    }

    class Task {
        +int id
        +string task_code
        +int project_id
        +int sprint_id
        +int requirement_id
        +string title
        +text description
        +int assigned_to
        +string priority
        +int story_points
        +string status
        +date deadline
        +datetime created_at
    }

    class Risk {
        +int id
        +string risk_code
        +int project_id
        +string title
        +text description
        +string category
        +int probability
        +int impact
        +int risk_score
        +text mitigation
        +text contingency
        +int owner_id
        +string status
        +datetime created_at
        +level : str
        +badge_class : str
    }

    class TestCase {
        +int id
        +string tc_code
        +int project_id
        +int requirement_id
        +string title
        +text pre_conditions
        +text test_steps
        +text expected_result
        +text actual_result
        +string status
        +int executed_by
        +datetime executed_at
        +datetime created_at
    }

    class Bug {
        +int id
        +string bug_code
        +int project_id
        +int test_case_id
        +int task_id
        +int requirement_id
        +string title
        +text description
        +string severity
        +string priority
        +string status
        +int reported_by
        +int assigned_to
        +datetime created_at
    }

    User "1" -- "0..*" Project : creates >
    User "1" -- "0..*" ProjectMember : holds >
    User "1" -- "0..*" Task : works_on >
    User "1" -- "0..*" Risk : owns >
    User "1" -- "0..*" TestCase : executes >
    User "1" -- "0..*" Bug : reports >

    Project "1" *-- "0..*" ProjectMember : contains >
    Project "1" *-- "0..*" Requirement : defines >
    Project "1" *-- "0..*" Sprint : schedules >
    Project "1" *-- "0..*" Task : tracks >
    Project "1" *-- "0..*" Risk : registers >
    Project "1" *-- "0..*" TestCase : verifies >
    Project "1" *-- "0..*" Bug : logs >

    Requirement "1" o-- "0..*" Task : decomposes_to >
    Requirement "1" o-- "0..*" TestCase : validated_by >
    Requirement "1" o-- "0..*" Bug : impacted_by >

    Sprint "1" o-- "0..*" Task : commits >
    TestCase "1" o-- "0..*" Bug : generates_on_failure >
    Task "1" o-- "0..*" Bug : references >
```

---

## 3. UML Sequence Diagrams

### 3.1 Sequence 1: Test Case Execution & Automated Defect Generation

Demonstrates the core quality assurance workflow where an execution failure automatically triggers the creation of a linked defect report.

```mermaid
sequenceDiagram
    autonumber
    actor Tester as QA Tester (Student)
    participant Client as Browser (UI)
    participant QARoute as QA Controller (/qa)
    participant Models as SQLAlchemy Models
    participant DB as SQLite Database

    Tester ->> Client: Submits Test Execution (Status="Failed", Actual Result)
    Client ->> QARoute: POST /qa/test-cases/<id>/execute (with CSRF Token)
    QARoute ->> QARoute: Validate active session & project authorization
    QARoute ->> Models: db.session.get(TestCase, tc_id)
    Models ->> DB: SELECT * FROM test_cases WHERE id = ?
    DB -->> Models: TestCase Record
    QARoute ->> Models: Update tc.status="Failed", tc.actual_result=...

    alt If status == "Failed"
        QARoute ->> Models: Check if active Bug already exists for tc.id
        Models ->> DB: SELECT * FROM bugs WHERE test_case_id = ? AND status NOT IN ('Resolved', 'Closed')
        DB -->> Models: (None)
        QARoute ->> Models: Generate code "BUG-XXX", create Bug object (linked to tc.id, req.id, severity="Major")
        QARoute ->> Models: db.session.add(new_bug)
    end

    QARoute ->> DB: db.session.commit()
    DB -->> QARoute: Transaction Committed Successfully
    QARoute -->> Client: 302 Redirect to /qa/?tab=tests with flash alert
    Client -->> Tester: Renders updated QA table with auto-created Bug badge
```

### 3.2 Sequence 2: Project Creation & Ownership Bootstrap

```mermaid
sequenceDiagram
    autonumber
    actor Lead as Student Team Lead
    participant Client as Browser (UI)
    participant ProjRoute as Projects Controller (/projects)
    participant DB as SQLite Database

    Lead ->> Client: Fills Project Creation Form (Title, Domain, Dates, Objectives)
    Client ->> ProjRoute: POST /projects/create (CSRF Token)
    ProjRoute ->> ProjRoute: Validate required inputs, title length (3-150), date sequence
    ProjRoute ->> DB: INSERT INTO projects (title, domain, created_by, ...)
    ProjRoute ->> DB: db.session.flush() (Generates new project.id)
    ProjRoute ->> DB: INSERT INTO project_members (project_id, user_id, project_role='Team Lead')
    ProjRoute ->> DB: db.session.commit()
    ProjRoute ->> ProjRoute: session['active_project_id'] = project.id
    ProjRoute -->> Client: 302 Redirect to /projects/<id>
    Client -->> Lead: Display Project Workspace with SDLC module access
```

---

## 4. UML Activity Diagrams

### 4.1 Activity 1: Software Requirements Traceability Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Draft : Author Requirement (MoSCoW)
    Draft --> Approved : Team Lead & Faculty Review
    Approved --> In_Progress : Decomposed into Tasks & Sprint Planning
    In_Progress --> Implemented : All Linked Tasks Marked as Done
    Implemented --> Verified : QA Test Cases Executed & Passed
    Verified --> [*] : Traceability Verified Complete

    state In_Progress {
        [*] --> Tasks_Created
        Tasks_Created --> Kanban_Execution
        Kanban_Execution --> Tasks_Done
    }

    state Implemented {
        [*] --> Test_Authoring
        Test_Authoring --> Test_Execution
        Test_Execution --> Test_Passed : Pass
        Test_Execution --> Defect_Logged : Fail
        Defect_Logged --> Bug_Fixing : Task Assigned
        Bug_Fixing --> Re_Testing : Bug Resolved
        Re_Testing --> Test_Passed : Verify Pass
    }
```

### 4.2 Activity 2: Risk Exposure Evaluation Lifecycle

```mermaid
flowchart TD
    Start([Identify Software Hazard]) --> Input["Input Risk Parameters: Title, Category, Probability (1-5), Impact (1-5)"]
    Input --> Calc["Compute Risk Score = P x I"]
    Calc --> Decision{"Evaluate Score"}

    Decision -->|Score <= 6| Low["Assign Severity: Low (Green Badge)"]
    Decision -->|Score 7 - 12| Med["Assign Severity: Medium (Warning Badge)"]
    Decision -->|Score 13 - 19| High["Assign Severity: High (Danger Badge)"]
    Decision -->|Score >= 20| Crit["Assign Severity: Critical (Dark Badge)"]

    Low --> Doc["Document Mitigation & Contingency Strategy"]
    Med --> Doc
    High --> Doc
    Crit --> Doc

    Doc --> Status{"Status Lifecycle"}
    Status -->|Initial| Identified["Identified"]
    Identified --> Open["Open / Active Monitoring"]
    Open --> Mitigated["Mitigated (Plan Implemented)"]
    Mitigated --> Closed["Closed / Hazard Resolved"]
    Closed --> EndNode([Risk Register Updated])
```


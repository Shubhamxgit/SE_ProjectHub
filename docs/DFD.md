# Data Flow Diagrams (DFD)
## SE ProjectHub – Student Software Project Management System
**Document Identifier:** SE-PROJECTHUB-DFD-V1.0  
**Methodology:** Gane & Sarson / Yourdon Notation via Mermaid  
**Academic Year:** 2026  
**Status:** Implemented & Verified  

---

## 1. Context-Level DFD (Level 0 DFD)

The Context Diagram portrays **SE ProjectHub** as a centralized software engineering management process, defining all external entities and high-level data streams entering and leaving the boundary.

```mermaid
flowchart TD
    subgraph Entities ["External Entities"]
        Student["Student Developer / Tester"]
        Lead["Student Team Lead"]
        Faculty["Faculty Project Guide"]
        Admin["System Administrator"]
    end

    System(("0.0 <br/> SE ProjectHub <br/> Core System"))

    Student --> |Credentials, Task Progress, Test Executions| System
    System --> |Session Tokens, Assigned Tasks, QA Status| Student

    Lead --> |Project Info, Member Allocations, Requirements, Sprints, Risks| System
    System --> |Workspace Access, Sprint Velocity, Project Audit Logs| Lead

    Faculty --> |Login Credentials, Project Evaluation Queries| System
    System --> |Project Health Dashboards, Traceability Matrices, Viva Defense PDFs| Faculty

    Admin --> |Admin Credentials, Faculty Provisioning Details| System
    System --> |Institutional Audit Metrics, Account Creation Status| Admin
```

---

## 2. Level 1 Data Flow Diagram (Decomposed Functional Processes)

The Level 1 diagram breaks the central system into eight coordinated sub-processes, identifying communication paths with our six persistent SQLite data stores (`D1` through `D6`).

```mermaid
flowchart TD
    %% External Entities
    User["User (Student / Faculty / Admin)"]
    Lead["Project Team Lead"]
    Tester["QA Tester"]
    Evaluator["Faculty Guide / Evaluator"]

    %% Processes
    P1(("1.0 <br/> Auth & Session <br/> Management"))
    P2(("2.0 <br/> Project & Team <br/> Allocation"))
    P3(("3.0 <br/> Requirements <br/> Engineering"))
    P4(("4.0 <br/> Sprint & Kanban <br/> Execution"))
    P5(("5.0 <br/> Software Risk <br/> Governance"))
    P6(("6.0 <br/> QA Testing & <br/> Bug Logging"))
    P7(("7.0 <br/> Dashboard <br/> Analytics"))
    P8(("8.0 <br/> RTM Matrix & <br/> Viva Reports"))

    %% Data Stores
    D1[("D1: Users Store")]
    D2[("D2: Projects & Members Store")]
    D3[("D3: Requirements Store")]
    D4[("D4: Sprints & Tasks Store")]
    D5[("D5: Risk Register Store")]
    D6[("D6: Test Cases & Bugs Store")]

    %% Process 1: Auth
    User --> |Register / Login Details| P1
    P1 <--> |Read / Write Scrypt Credentials| D1
    P1 --> |Authenticated Session| User

    %% Process 2: Projects
    Lead --> |Project Spec & Team Emails| P2
    P2 <--> |Verify Registered Users| D1
    P2 <--> |Store Project & Roster| D2
    P2 --> |Workspace Authorization| Lead

    %% Process 3: Requirements
    Lead --> |MoSCoW Requirements (REQ-XXX)| P3
    P3 <--> |Store & Query Specs| D3
    P3 <--> |Validate Project ID| D2

    %% Process 4: Sprints & Kanban
    Lead & User --> |Sprints & Task Moves (TSK-XXX)| P4
    P4 <--> |Store Tasks & Sprints| D4
    P4 <--> |Link Requirement IDs| D3

    %% Process 5: Risks
    Lead --> |Risk Hazards P x I| P5
    P5 <--> |Store Risk Register (RSK-XXX)| D5
    P5 <--> |Validate Project ID| D2

    %% Process 6: QA & Testing
    Tester --> |Execute Tests & Actual Results| P6
    P6 <--> |Read/Write Test Cases (TC-XXX)| D6
    P6 <--> |Link Requirement IDs| D3
    P6 -.-> |Auto-Provision Linked Defect (BUG-XXX)| D6

    %% Process 7: Analytics
    Evaluator & User --> |Request Dashboard Metrics| P7
    P7 <--> |Aggregate Relational Records| D2 & D3 & D4 & D5 & D6
    P7 --> |Render 7 KPI Visualizations| Evaluator & User

    %% Process 8: RTM Engine
    Evaluator & Lead --> |Generate RTM & CSV/Print| P8
    P8 <--> |Join Req -> Task -> Test -> Bug| D3 & D4 & D6
    P8 --> |Stream CSV & Print Viva Defense Report| Evaluator & Lead
```

---

## 3. Level 2 Data Flow Diagrams

### 3.1 Level 2.1 DFD: QA Test Execution & Automated Defect Generation

Illustrates how execution data cascades into defect tracking.

```mermaid
flowchart LR
    Tester["QA Tester"]
    P6_1(("6.1 <br/> Validate <br/> Test Script"))
    P6_2(("6.2 <br/> Record <br/> Actual Result"))
    P6_3(("6.3 <br/> Evaluate <br/> Pass / Fail"))
    P6_4(("6.4 <br/> Auto-Generate <br/> Defect"))

    D6[("D6: Test Cases & Bugs Store")]
    D3[("D3: Requirements Store")]

    Tester --> |Execution Form Data| P6_1
    P6_1 <--> |Fetch TestCase Spec| D6
    P6_1 --> P6_2
    P6_2 --> |Save Status & Timestamp| D6
    P6_2 --> P6_3

    P6_3 --> |Status == 'Failed'| P6_4
    P6_3 --> |Status == 'Passed'| Complete([Execution Recorded])

    P6_4 <--> |Check Existing Active Defect| D6
    P6_4 <--> |Inherit Requirement ID| D3
    P6_4 --> |INSERT BUG-XXX Record| D6
    P6_4 --> Complete
```

### 3.2 Level 2.2 DFD: Requirements Traceability Matrix (RTM) Engine

Illustrates the end-to-end data assembly for academic viva defense audits.

```mermaid
flowchart TD
    User["Student Lead / Faculty Evaluator"]
    QueryFilters["Filter Parameters: Project ID, Category, Priority, Gap"]

    P8_1(("8.1 <br/> Enforce Project <br/> Authorization"))
    P8_2(("8.2 <br/> Query <br/> Requirements"))
    P8_3(("8.3 <br/> Map Forward <br/> Linked Tasks"))
    P8_4(("8.4 <br/> Map Forward <br/> Test Cases"))
    P8_5(("8.5 <br/> Associate <br/> Defects"))
    P8_6(("8.6 <br/> Evaluate Gaps <br/> & Health %"))
    P8_7(("8.7 <br/> Format HTML / <br/> CSV / Print"))

    D2[("D2: Projects")]
    D3[("D3: Requirements")]
    D4[("D4: Tasks")]
    D6[("D6: QA & Bugs")]

    User --> QueryFilters
    QueryFilters --> P8_1
    P8_1 <--> |Verify User Membership| D2
    P8_1 --> P8_2

    P8_2 <--> |SELECT * FROM requirements| D3
    P8_2 --> P8_3

    P8_3 <--> |SELECT * FROM tasks WHERE requirement_id| D4
    P8_3 --> P8_4

    P8_4 <--> |SELECT * FROM test_cases WHERE requirement_id| D6
    P8_4 --> P8_5

    P8_5 <--> |SELECT * FROM bugs WHERE test_case_id OR requirement_id| D6
    P8_5 --> P8_6

    P8_6 --> |Compute Coverage & Gaps| P8_7
    P8_7 --> |Interactive View / RFC 4180 CSV / Landscape Print| User
```


# Academic Project Report & Presentation Guide
**SE ProjectHub — Student Software Project Management System**  
**Document Identifier:** `APR-SE-PROJECTHUB-V1.0`  
**Purpose:** Standard Academic Report Template & 15-Minute Defense Viva Presentation Outline

---

# PART 1: Comprehensive Academic Project Report Structure

The following chapter outline provides the formal academic dissertation structure required for university capstone submissions, accredited under ABET / IEEE software engineering curriculum guidelines.

```mermaid
flowchart TD
    Ch1["Chapter 1: Introduction & Problem Statement"] --> Ch2["Chapter 2: Literature Review & Comparative Analysis"]
    Ch2 --> Ch3["Chapter 3: Software Requirements Specification (SRS)"]
    Ch3 --> Ch4["Chapter 4: System Architecture & Design (SDD)"]
    Ch4 --> Ch5["Chapter 5: Implementation & Blueprint Architecture"]
    Ch5 --> Ch6["Chapter 6: Quality Assurance & Testing Strategy"]
    Ch6 --> Ch7["Chapter 7: Experimental Results, RTM & Evaluation"]
    Ch7 --> Ch8["Chapter 8: Conclusion & Future Scope"]
    Ch8 --> Ch9["Chapter 9: References & Academic Bibliography"]
```

---

### Chapter 1: Introduction & Problem Statement
- **1.1 Background:** The pedagogical challenge of teaching undergraduate and graduate software engineering courses where student teams struggle to maintain traceability between initial requirements, development tasks, sprint goals, and quality assurance.
- **1.2 Problem Statement:** Commercial tools (Jira, Linear, GitHub Projects) are either fragmented, overly complex, or lack native educational features such as automated Requirements Traceability Matrix (RTM) calculation, risk scoring, and student-faculty evaluation parity.
- **1.3 Project Objectives:**
  1. Build a unified, lightweight, locally verifiable web application covering all core SDLC phases.
  2. Implement strict Role-Based Access Control (RBAC) isolating student projects while giving faculty comprehensive audit capability.
  3. Ensure full bi-directional traceability from Requirement to Task, Test Case, and Defect.
- **1.4 Scope of the Project:** Desktop-first, responsive web application implemented in Python/Flask with 10 integrated modules and 136 automated regression tests.

---

### Chapter 2: Literature Review & Comparative Analysis
- **2.1 Review of Existing Systems:**
  - *Jira Software:* Enterprise-grade, heavy configuration overhead, steep learning curve for one-semester courses.
  - *Trello / GitHub Projects:* Excellent Kanban simplicity, but lacks MoSCoW requirements prioritization, formal test case management, and quantitative risk scoring.
  - *TestRail / Zephyr:* Specialized QA tools that require separate licenses and external integration.
- **2.2 Comparative Matrix:**

| Feature | Jira | Trello | GitHub Projects | **SE ProjectHub** |
| :--- | :---: | :---: | :---: | :---: |
| Student-Faculty Role Parity | ❌ | ❌ | ❌ | **✅ Built-in** |
| MoSCoW Prioritization | Add-on | ❌ | ❌ | **✅ Native** |
| Quantitative Risk Matrix ($P \times I$) | ❌ | ❌ | ❌ | **✅ Native** |
| Integrated QA Test Execution | Add-on | ❌ | ❌ | **✅ Native** |
| Automated Bug Creation on Test Fail | ❌ | ❌ | ❌ | **✅ Automated** |
| Dynamic RTM Report & Gap Detection | Add-on | ❌ | ❌ | **✅ Built-in (CSV & Print)** |
| 100% Offline / Local Verification | ❌ | ❌ | ❌ | **✅ Self-contained** |

---

### Chapter 3: Software Requirements Specification (SRS)
- **3.1 User Personas:** Student Developer, Team Lead / Scrum Master, Faculty Evaluator, System Administrator.
- **3.2 Functional Requirements:** Formal specification of 26 core functional requirements categorized under Authentication, Projects, Requirements, Kanban, Sprints, Risks, QA Testing, Analytics, and RTM Reporting.
- **3.3 Non-Functional Requirements (NFRs):** Response time under 200ms, CSRF defense across all forms, session fixation protection, SQL injection resilience, and mobile-responsive viewport.
- *(Reference: Full IEEE 830 specification in `docs/SRS.md`)*.

---

### Chapter 4: System Architecture & Design (SDD)
- **4.1 Architectural Pattern:** Layered 3-tier Model-View-Controller (MVC) implemented via Flask Application Factory pattern.
- **4.2 Component Modularization:** 9 distinct Flask Blueprints (`main`, `auth`, `projects`, `requirements`, `tasks`, `sprints`, `risks`, `qa`, `reports`).
- **4.3 Relational Data Modeling:** Relational schema comprising 9 tables with strict foreign keys, index optimization, and explicit cascade deletion rules.
- **4.4 Design Diagrams:** Complete UML 2.5 Use Case diagrams, Class diagrams, Sequence diagrams, and Data Flow Diagrams.
- *(References: `docs/SDD.md`, `docs/UML_DIAGRAMS.md`, `docs/DFD.md`, and `docs/DATABASE_SCHEMA.md`)*.

---

### Chapter 5: Implementation & Blueprint Architecture
- **5.1 Technology Stack Rationale:** Python 3.10+, Flask 3.0, SQLAlchemy 2.0 ORM, SQLite 3, WTForms/Flask-WTF, Bootstrap 5.3.
- **5.2 Security Engineering:**
  - Password hashing utilizing Werkzeug's PBKDF2/scrypt implementation.
  - CSRF protection powered by `Flask-WTF` tokens across all POST/PUT/DELETE interactions.
  - Project authorization decorators (`@require_project_member`, `@require_project_owner`) preventing unauthorized horizontal or vertical privilege escalation.
- **5.3 Database Migration Engineering:** Implementation of `migrate_db.py` providing non-destructive `ALTER TABLE` schema evolution with automated safety backups.

---

### Chapter 6: Quality Assurance & Testing Strategy
- **6.1 Test Strategy:** Test-Driven Development (TDD) and comprehensive regression testing using `pytest`.
- **6.2 In-Memory Fixture Isolation:** Execution against `sqlite:///:memory:` with `PRAGMA foreign_keys = ON` ensuring zero test contamination.
- **6.3 Test Inventory:** Comprehensive breakdown of 136 automated test cases spanning functional logic, edge conditions, security violations, and mathematical algorithms.
- *(Reference: Complete Software Test Plan in `docs/TEST_PLAN.md`)*.

---

### Chapter 7: Experimental Results, RTM & Evaluation
- **7.1 Traceability Verification:** Demonstration of forward and backward traceability across the requirement lifecycle.
- **7.2 Mathematical Validation:** Verification of Sprint Velocity ($\sum \text{Story Points}$) and Risk Severity ($\text{Probability} \times \text{Impact}$).
- **7.3 Gap Analysis Evaluation:** Accuracy of automated warnings for unimplemented requirements, unverified test cases, and active defects.
- **7.4 Test Suite Performance:** Execution of all 136 tests completing within 4.5 seconds on standard hardware.

---

### Chapter 8: Conclusion & Future Scope
- **8.1 Summary of Contributions:** Successful realization of a fully integrated, zero-dependency, open-source project management platform tailored for software engineering education.
- **8.2 Academic Impact:** Simplifies capstone project auditing for faculty while reinforcing rigorous engineering habits for students.
- **8.3 Future Roadmap:** Real-time WebSockets, GitHub webhook integration, and automated CI/CD result ingestion.
- *(Reference: Complete roadmap in `docs/LIMITATIONS_AND_FUTURE_WORK.md`)*.

---

### Chapter 9: References & Academic Bibliography
1. IEEE Std 830-1998: *IEEE Recommended Practice for Software Requirements Specifications*.
2. IEEE Std 829-2008: *IEEE Standard for Software and System Test Documentation*.
3. Sommerville, I. (2015). *Software Engineering* (10th ed.). Pearson.
4. Pressman, R. S., & Maxim, B. R. (2020). *Software Engineering: A Practitioner's Approach* (9th ed.). McGraw-Hill.
5. Martin, R. C. (2008). *Clean Code: A Handbook of Agile Software Craftsmanship*. Prentice Hall.
6. Flask Documentation: *Application Factories and Modular Blueprints with Flask*. https://flask.palletsprojects.com/

---

# PART 2: 15-Minute Defense Viva Presentation Outline

The following slide-by-slide structure is tailored for the final academic defense viva, keeping within the strict 15-minute presentation window.

```mermaid
timeline
    title 15-Minute Project Defense Viva Schedule
    00:00 - 02:00 : Motivation & Problem Statement (Slides 1-2)
    02:00 - 04:30 : Architecture & Data Model (Slides 3-4)
    04:30 - 07:30 : Core Modules & Workflows (Slides 5-6)
    07:30 - 10:30 : RTM Engine & Automated Defect Flow (Slides 7-8)
    10:30 - 13:00 : Verification: 136 Tests & Security (Slides 9-10)
    13:00 - 15:00 : Conclusion, Future Scope & Q&A (Slides 11-12)
```

---

### Slide 1: Title & Project Metadata (0:00 – 1:00)
- **Title:** SE ProjectHub — Student Software Project Management System
- **Subtitle:** Integrated Requirements Engineering, Agile Kanban, Risk Assessment, and Requirements Traceability Matrix for Academia
- **Candidate / Team Details:** Student Name(s), University ID, Department of Computer Science & Engineering
- **Faculty Advisor:** Faculty Supervisor Name & Designation
- **Talking Point:** *"Good morning, respected members of the evaluation committee. Today, we present SE ProjectHub, an engineering-first platform designed to solve the traceability and assessment gap in software project education."*

---

### Slide 2: Problem Statement & Academic Motivation (1:00 – 2:00)
- **Core Dilemma:** Commercial tools (Jira, Trello) are disjointed; students often write code disconnected from requirements, while faculty have no reliable audit trail to assess if delivered features match initial promises.
- **Our Vision:** A single, cohesive platform where every task, test case, and bug links directly back to an approved requirement with automated gap detection.
- **Talking Point:** *"In university capstone projects, instructors typically receive a final code repository and an SRS document written months earlier with zero verifiable connection between them. SE ProjectHub closes this loop."*

---

### Slide 3: System Architecture & Modular Blueprints (2:00 – 3:30)
- **Architecture:** Layered 3-tier MVC using Flask Application Factory.
- **Modular Blueprint Structure:** 9 independent Blueprints with decoupled route handlers.
- **Security Posture:** Session encryption, CSRF token validation, and RBAC authorization decorators (`@require_project_member`).
- **Visual:** Architectural block diagram from `docs/SDD.md`.

---

### Slide 4: Relational Data Model & Integrity Rules (3:30 – 4:30)
- **Entities:** 9 core tables (`User`, `Project`, `ProjectMember`, `Requirement`, `Sprint`, `Task`, `Risk`, `TestCase`, `Bug`).
- **Referential Integrity:** `ON DELETE CASCADE` for parent-child project trees; `ON DELETE SET NULL` for traceability links to preserve audit records.
- **Visual:** ERD diagram from `docs/DATABASE_SCHEMA.md`.

---

### Slide 5: Requirements Engineering & Agile Kanban (4:30 – 6:00)
- **MoSCoW Prioritization:** Structured categorisation into *Must*, *Should*, *Could*, and *Won't Have*.
- **Kanban Workflow:** Drag/status workflow from *To Do* $\to$ *In Progress* $\to$ *Review* $\to$ *Done* with Fibonacci story points.
- **Sprint Management:** Timeboxed sprint lifecycles with dynamic completed story points and velocity calculation.

---

### Slide 6: Risk Management & QA Verification (6:00 – 7:30)
- **Quantitative Risk Scoring:** $\text{Risk Score} = \text{Probability (1–5)} \times \text{Impact (1–5)}$, classified into Low, Medium, High, and Critical.
- **QA Test Execution:** Test cases with explicit steps, preconditions, and pass/fail states.
- **Automated Defect Logging:** Executing a test with status `Failed` automatically triggers bug creation pre-populated with test and requirement associations.

---

### Slide 7: The RTM Engine: Bi-Directional Traceability (7:30 – 9:00)
- **Forward Traceability:** Requirement $\longrightarrow$ Task $\longrightarrow$ Test Case $\longrightarrow$ Bug.
- **Backward Traceability:** Bug $\longrightarrow$ Test Case $\longrightarrow$ Task $\longrightarrow$ Requirement.
- **Visual:** Flow diagram showing traceability chain from `docs/RTM_GUIDE.md`.

---

### Slide 8: Automated Gap Detection & Reporting (9:00 – 10:30)
- **Real-time Gap Flags:**
  - 🟡 *No Tasks Linked* (Unimplemented scope).
  - 🟠 *No Tests Linked* (Unverified requirement).
  - 🔴 *Failed Test / Active Defects* (Quality blockers).
- **Export Capabilities:** One-click CSV export and clean academic printable view with evaluation signature blocks.

---

### Slide 9: Automated Testing & Verification Suite (10:30 – 12:00)
- **Harness:** `pytest` executing against an isolated `sqlite:///:memory:` database.
- **Test Metrics:**
  - **136 Total Tests** across 10 specialized test modules.
  - **100% Pass Rate** with 0 regressions.
  - Zero disk mutations during test execution.
- **Visual:** Table of 10 test suites and passing pytest output summary.

---

### Slide 10: Non-Destructive Migrations & Database Reliability (12:00 – 13:00)
- **Migration Strategy:** Implemented `flask migrate-db` CLI command.
- **Zero Data Loss:** Safe non-destructive schema migration using dynamic SQLite inspection and timestamped backups.
- **Talking Point:** *"When new schema columns like project objectives were introduced, our automated migration ensured zero data loss and complete backward compatibility without resetting student databases."*

---

### Slide 11: Limitations & Future Roadmap (13:00 – 14:00)
- **Current Limitations:** SQLite concurrency boundaries; polling-based UI updates; manual test logging.
- **Future Roadmap:** Real-time WebSockets, GitHub webhook commit linking, and automated CI/CD pipeline result ingestion.

---

### Slide 12: Conclusion & Q&A Viva Defense (14:00 – 15:00)
- **Summary:** SE ProjectHub delivers an academic-ready, robust, and verified software engineering management system.
- **Committee Q&A Invitation:** *"Thank you for your time and attention. We now welcome questions from the evaluation committee."*

---

# PART 3: Anticipated Viva Questions & Defense Guide

### Q1: Why did you build a custom platform instead of using Jira or GitHub Projects?
> **Answer:** *"Commercial platforms are built for commercial engineering teams, not academic courses. They lack built-in student-faculty role parity, do not natively calculate quantitative risk matrices, and require complex, expensive third-party plugins to generate a Requirements Traceability Matrix. SE ProjectHub was purpose-built to enforce software engineering educational standards out-of-the-box."*

### Q2: How does your system guarantee that non-member students cannot access another team's project?
> **Answer:** *"We implemented defense-in-depth: At the route layer, custom Flask decorators (`@require_project_member`) query the `project_members` association table using the authenticated user's session ID. If no membership record exists, an immediate HTTP 403 Forbidden is raised before any business logic executes. Furthermore, faculty accounts have a dedicated permission override allowing cross-project evaluation."*

### Q3: What happens when a requirement is deleted? Do linked tasks and tests disappear?
> **Answer:** *"No. We specifically configured foreign key constraints on `Task.requirement_id` and `TestCase.requirement_id` with `ON DELETE SET NULL`. If a requirement is removed, the associated tasks and historical test execution records are preserved for audit purposes, rather than being destructively purged."*

### Q4: How is sprint velocity calculated?
> **Answer:** *"Sprint velocity is dynamically computed as the sum of Fibonacci story points for all tasks assigned to that sprint that have reached the `done` status. Tasks still in `todo`, `in_progress`, or `review` are excluded from velocity until completed."*

### Q5: How did you verify the platform's reliability?
> **Answer:** *"We developed an extensive suite of 136 automated pytest cases spanning 10 test modules. The tests run against an isolated in-memory SQLite database with foreign keys strictly enabled, testing models, route security, CSRF protection, RBAC policies, and reporting algorithms. All 136 tests pass with 100% success."*


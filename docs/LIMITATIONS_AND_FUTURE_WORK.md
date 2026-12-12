# Project Limitations & Future Work
**SE ProjectHub — Student Software Project Management System**  
**Document Identifier:** `LFW-SE-PROJECTHUB-V1.0`

---

## 1. Introduction

**SE ProjectHub** was architected to serve academic institutions as a unified software engineering project management and assessment platform. While the system fully implements all required core workflows across Requirements Engineering, Agile Kanban, Sprint Management, Risk Management, QA Testing, and Requirements Traceability Matrix (RTM) generation, certain engineering boundaries exist by design or due to academic scoping.

This document outlines the current technical limitations and establishes an evolutionary roadmap for enterprise and multi-campus adoption.

---

## 2. Current System Limitations

### 2.1 Architectural & Concurrency Constraints
- **SQLite Concurrency Bottlenecks:** SQLite relies on database-level locking for write transactions (`BEGIN EXCLUSIVE`). Under heavy concurrent write operations (e.g., hundreds of students simultaneously submitting tasks during lab evaluations), SQLite may experience database lock timeouts.
- **Synchronous Request Processing:** All analytics aggregations and RTM queries execute synchronously within the WSGI request-response cycle. While highly performant for small-to-medium student projects (< 1,000 work items), larger multi-thousand record datasets would benefit from background worker processing.

### 2.2 Collaboration & Real-Time Limitations
- **HTTP Request-Response Kanban Updates:** Kanban task movements require standard HTTP form submissions or page refreshes. Real-time multi-user drag-and-drop synchronization (via WebSockets) is not implemented in the current baseline.
- **Local Notification Mocking:** Member invitations and bug notifications occur via flash alerts and in-app status updates; an external SMTP mail server integration is not bound by default.

### 2.3 Quality Assurance & Automation Scope
- **Manual Test Execution Logging:** The platform records test cases, execution histories (`Passed` / `Failed`), and triggers defect reports automatically. However, it does not physically execute automated unit tests from a code repository (e.g., triggering pytest via an embedded runner).
- **Attachment Storage:** Test case screenshots and error logs are stored as text descriptions; binary asset upload to an S3-compatible object store is not integrated.

---

## 3. Future Work & Enhancement Roadmap

```mermaid
flowchart LR
    subgraph Milestone_1["Phase 1: Real-Time & Collaboration"]
        WS["WebSockets / Flask-SocketIO"]
        RTC["Live Collaborative Kanban Board"]
    end

    subgraph Milestone_2["Phase 2: Version Control Integration"]
        GH["GitHub & GitLab Webhooks"]
        CommitLink["Commit-to-Task Linkage (e.g. 'closes #REQ-001')"]
    end

    subgraph Milestone_3["Phase 3: CI/CD & Automated QA"]
        Runner["Automated Test Runner Service"]
        TestIngest["JUnit / Pytest XML Ingestion into RTM"]
    end

    subgraph Milestone_4["Phase 4: Enterprise Scalability"]
        PG["PostgreSQL & SQLAlchemy Connection Pool"]
        SSO["OAuth2 / SAML Institutional SSO"]
        Celery["Celery & Redis Worker Queue"]
    end

    Milestone_1 --> Milestone_2
    Milestone_2 --> Milestone_3
    Milestone_3 --> Milestone_4
```

### 3.1 Phase 1: Real-Time Collaborative Workspace
- **Flask-SocketIO Integration:** Implement WebSocket channels per project workspace. When one team member moves a Kanban card or executes a test, all connected team members' screens update instantly without reloading.
- **Live Activity Stream:** A live audit feed displaying real-time events (e.g., *"Alice linked REQ-004 to Task #12"*).

### 3.2 Phase 2: Git Repository & Commit Integration
- **Webhook Receivers:** Expose secure webhook endpoints for GitHub, GitLab, and Bitbucket.
- **Commit & PR Traceability:** Automatically parse commit messages (e.g., `git commit -m "Implement Auth [REQ-001] [TASK-004]"`) to automatically update task status and link code revisions directly to the RTM.

### 3.3 Phase 3: Automated CI/CD & Test Result Ingestion
- **Automated QA Pipeline:** Allow students to link a GitHub Actions or GitLab CI pipeline.
- **JUnit/xUnit XML Parser:** When a pipeline finishes, SE ProjectHub ingests the test execution XML, automatically marking linked test cases as `Passed` or `Failed` and opening defects on pipeline regressions.

### 3.4 Phase 4: Enterprise Scalability & Institutional SSO
- **PostgreSQL Migration:** Transition from SQLite to PostgreSQL with connection pooling (`PgBouncer`) for university-wide deployments supporting thousands of concurrent active students.
- **Institutional SSO:** Enable single sign-on using SAML 2.0 and OAuth2 (Google Workspace for Education, Microsoft 365 / Entra ID, Canvas LMS LTI integration).
- **Background Job Queue:** Implement Celery with Redis for asynchronous PDF report rendering, email digest dispatching, and heavy analytics recalculations.


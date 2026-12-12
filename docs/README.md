# SE ProjectHub Documentation Master Index

Welcome to the comprehensive technical and academic documentation for **SE ProjectHub — Student Software Project Management System**.

This repository contains full software engineering lifecycle documentation developed under IEEE and academic curriculum standards. Every document reflects the actual implementation of the application across all 10 modules and 136 automated tests.

---

## 📚 Documentation Catalog

| Document | File Name | Standard / Format | Scope & Description |
| :--- | :--- | :--- | :--- |
| **Software Requirements Specification** | [`SRS.md`](file:///c:/Users/singh/Desktop/SE_ProjectHub/docs/SRS.md) | IEEE Std 830-1998 | Functional requirements (FR-01 to FR-26), NFRs, MoSCoW prioritization, user personas, and test mapping. |
| **Software Design Document** | [`SDD.md`](file:///c:/Users/singh/Desktop/SE_ProjectHub/docs/SDD.md) | IEEE Std 1016 | 3-tier MVC architecture, 9 Flask Blueprints, security framework, RBAC decorators, and UI wireframe hierarchy. |
| **UML Diagrams** | [`UML_DIAGRAMS.md`](file:///c:/Users/singh/Desktop/SE_ProjectHub/docs/UML_DIAGRAMS.md) | UML 2.5 (Mermaid) | Use Case Diagram, full ORM Class Diagram, Sequence Diagrams (auto-defect generation), and Activity Diagrams. |
| **Data Flow Diagrams** | [`DFD.md`](file:///c:/Users/singh/Desktop/SE_ProjectHub/docs/DFD.md) | Yourdon / DeMarco | Context Level 0 DFD, Level 1 decomposed into 8 processes and 6 data stores, and Level 2 execution flows. |
| **Database Schema & Data Dictionary** | [`DATABASE_SCHEMA.md`](file:///c:/Users/singh/Desktop/SE_ProjectHub/docs/DATABASE_SCHEMA.md) | Relational SQL / ERD | Detailed table specifications for all 9 entities, field data types, foreign keys, cascade rules, and indexes. |
| **Relational Model Overview** | [`models.md`](file:///c:/Users/singh/Desktop/SE_ProjectHub/docs/models.md) | ER Diagram / Markdown | Entity Relationship Diagram and database design specifications. |
| **Requirements Traceability Guide** | [`RTM_GUIDE.md`](file:///c:/Users/singh/Desktop/SE_ProjectHub/docs/RTM_GUIDE.md) | RTM Specification | Bi-directional traceability ($Req \leftrightarrow Task \leftrightarrow Test \leftrightarrow Bug$), automated gap detection, CSV export, and print view. |
| **Software Test Plan** | [`TEST_PLAN.md`](file:///c:/Users/singh/Desktop/SE_ProjectHub/docs/TEST_PLAN.md) | IEEE Std 829-2008 | Test strategy, in-memory SQLite fixtures, security verification, and complete catalog of all 136 automated test cases. |
| **Installation & User Guide** | [`USER_GUIDE.md`](file:///c:/Users/singh/Desktop/SE_ProjectHub/docs/USER_GUIDE.md) | User Operations Manual | Setup instructions, virtualenv configuration, `flask migrate-db` and `flask init-db` CLI tools, and role workflows. |
| **Limitations & Future Work** | [`LIMITATIONS_AND_FUTURE_WORK.md`](file:///c:/Users/singh/Desktop/SE_ProjectHub/docs/LIMITATIONS_AND_FUTURE_WORK.md) | Roadmap & Scope | Architectural boundaries (SQLite concurrency, HTTP polling) and 4-phase evolutionary roadmap (WebSockets, Git hooks, CI/CD). |
| **Academic Report & Defense Viva** | [`ACADEMIC_REPORT_AND_PRESENTATION.md`](file:///c:/Users/singh/Desktop/SE_ProjectHub/docs/ACADEMIC_REPORT_AND_PRESENTATION.md) | Academic Guide | Complete 9-chapter university project report structure, 15-minute slide-by-slide viva presentation, and anticipated Q&A defense. |

---

## 🛠️ Verification & Test Suite Summary

The application is backed by **136 automated tests** with 100% pass rate:

```powershell
pytest -q
# 136 passed in 4.14s
```

### Module Breakdown:
1. `tests/test_step1.py`: Core application factory and models (8 tests)
2. `tests/test_step2.py`: Authentication, registration, and sessions (12 tests)
3. `tests/test_step2_security.py`: CSRF protection, SQLi resilience, and RBAC security (14 tests)
4. `tests/test_step3.py`: Project management and team membership (18 tests)
5. `tests/test_requirements.py`: Requirements engineering and MoSCoW prioritization (14 tests)
6. `tests/test_tasks.py`: Agile Kanban workflows and story points (16 tests)
7. `tests/test_sprints.py`: Sprint lifecycles, date validations, and velocity (14 tests)
8. `tests/test_risks.py`: Risk scoring ($P \times I$) and mitigation registers (12 tests)
9. `tests/test_qa.py`: Test case execution and automated bug tracking (16 tests)
10. `tests/test_reports.py`: Dashboard analytics, RTM matrix, and report export (12 tests)

---

## 🚀 Quick Start
```powershell
# 1. Activate virtual environment
.\venv\Scripts\Activate.ps1

# 2. Run safe database migration
flask migrate-db

# 3. Start development server
flask run --port 5000
```
Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.


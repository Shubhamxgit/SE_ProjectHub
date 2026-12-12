# Installation & User Guide
**SE ProjectHub — Student Software Project Management System**  
**Document Identifier:** `UG-SE-PROJECTHUB-V1.0`

---

## 1. System Requirements & Prerequisites

### 1.1 Operating Systems
- **Windows:** Windows 10 / 11 (64-bit) with PowerShell 5.1+ or PowerShell Core.
- **macOS:** macOS 11 (Big Sur) or newer.
- **Linux:** Ubuntu 20.04+, Debian 11+, Fedora, or Arch Linux.

### 1.2 Software Dependencies
- **Python:** Python 3.8 to 3.12 (Python 3.10+ recommended).
- **Package Manager:** `pip` (Python package installer).
- **Database Engine:** SQLite 3 (embedded with Python standard library).
- **Web Browser:** Any modern web browser (Google Chrome, Mozilla Firefox, Microsoft Edge, Safari).

---

## 2. Installation & Quick Start

### 2.1 Step-by-Step Setup

#### Step 1: Open Terminal & Navigate to Directory
```powershell
# Open terminal in the project directory
cd c:\Users\singh\Desktop\SE_ProjectHub
```

#### Step 2: Create and Activate Virtual Environment
```powershell
# Create virtual environment
python -m venv venv

# Activate on Windows (PowerShell)
.\venv\Scripts\Activate.ps1

# Activate on macOS/Linux (Bash/Zsh)
# source venv/bin/activate
```

#### Step 3: Install Required Packages
```powershell
pip install -r requirements.txt
```

#### Step 4: Configure Environment Variables (Optional)
Create a `.env` file in the project root if custom configuration is required:
```ini
FLASK_APP=run.py
FLASK_ENV=development
SECRET_KEY=your-secure-random-secret-key-here
DATABASE_URL=sqlite:///instance/se_projecthub.db
```

---

## 3. Database Administration & CLI Commands

SE ProjectHub provides built-in Flask CLI commands for database setup, migrations, and administrative user creation.

### 3.1 Safe Schema Migration (`flask migrate-db`)
To inspect and automatically apply schema updates (e.g., adding missing columns such as `projects.objectives`) **without losing existing data**:
```powershell
flask migrate-db
```
*Note: This command automatically creates a timestamped safety backup in the `instance/` directory prior to modifying the database.*

### 3.2 Fresh Database Initialization (`flask init-db`)
To initialize a fresh database schema:
```powershell
flask init-db
```
> [!CAUTION]
> `flask init-db` is intended for fresh installs. It should only be run when setting up an empty project.

### 3.3 Create Administrative & Faculty Accounts
```powershell
# Create or promote a user to Faculty role
flask create-faculty --email faculty@university.edu --name "Prof. Davis"

# Create or promote a user to System Administrator role
flask create-admin --email admin@university.edu --name "System Administrator"
```

---

## 4. Launching the Application

### 4.1 Development Mode
Run using Flask CLI or Python:
```powershell
# Using Flask CLI
flask run --port 5000

# Or directly with python
python run.py
```
Open your web browser and navigate to:
```
http://127.0.0.1:5000
```

### 4.2 Production Deployment
For production deployment, use a WSGI server:
- **Windows:** Waitress
  ```powershell
  pip install waitress
  waitress-serve --port=5000 run:app
  ```
- **Linux:** Gunicorn
  ```bash
  pip install gunicorn
  gunicorn -w 4 -b 0.0.0.0:5000 run:app
  ```

---

## 5. End-User Guide: Module Workflows

### 5.1 User Authentication & Profile
1. **Registration:** Navigate to `/auth/register`. Enter your full name, university email, and a secure password.
2. **Login:** Navigate to `/auth/login`. On successful authentication, you will be redirected to the Project Dashboard.
3. **Session Management:** The session is secured with HTTPOnly cookies and CSRF protection across all forms.

### 5.2 Project Workspace & Team Management
1. **Create Project:** Click **New Project** on the navigation bar. Provide Title, Description, and Objectives. You are automatically assigned as the project **Owner**.
2. **Team Members:** Navigate to **Project Settings $\to$ Members**. Add teammates by email and assign their role:
   - **Owner / Scrum Master:** Full administrative control, delete project, manage members.
   - **Member / Developer:** Create/edit requirements, tasks, sprints, risks, and test cases.
   - **Viewer / Stakeholder:** Read-only access to deliverables and dashboards.

### 5.3 Requirements Engineering (MoSCoW Prioritization)
1. **Define Requirements:** Go to **Requirements** tab. Click **Add Requirement**.
2. **MoSCoW Categorization:**
   - **Must Have:** Core mandatory features essential for MVP.
   - **Should Have:** High-priority features that can be deferred if necessary.
   - **Could Have:** Desirable enhancements that are low-impact.
   - **Won't Have:** Explicitly out-of-scope for the current release.
3. **Requirement Types:** Classify as **Functional** or **Non-Functional**.

### 5.4 Agile Kanban Board & Tasks
1. **Create Tasks:** Under **Kanban**, add tasks and optionally link them to a Requirement.
2. **Story Points:** Assign Fibonacci story points (1, 2, 3, 5, 8, 13) for effort estimation.
3. **Workflow Transitions:** Drag or move tasks through stages:
   $$\text{To Do} \longrightarrow \text{In Progress} \longrightarrow \text{Review} \longrightarrow \text{Done}$$

### 5.5 Sprint Management & Velocity
1. **Create Sprint:** Under **Sprints**, create an iteration with defined start and end dates.
2. **Sprint Backlog:** Assign Kanban tasks into the active sprint.
3. **Velocity Tracking:** As tasks move to `Done`, completed story points update dynamically.

### 5.6 Risk Management Register
1. **Identify Risks:** Under **Risks**, document potential project risks.
2. **Scoring:** Assign **Probability (1–5)** and **Impact (1–5)**. The platform computes:
   $$\text{Risk Score} = \text{Probability} \times \text{Impact} \quad (1 \le \text{Score} \le 25)$$
3. **Mitigation Plans:** Detail mitigation strategies and update risk status (`identified`, `mitigated`, `occurred`, `closed`).

### 5.7 QA Test Cases & Automated Bug Tracking
1. **Author Test Cases:** Under **QA Testing**, define test steps, preconditions, and expected outcomes.
2. **Execute Tests:** Run a test case and log status:
   - **Passed:** Automatically updates test status and RTM matrix.
   - **Failed:** Automatically opens a defect creation prompt with linked test case ID and requirement ID.
3. **Bug Lifecycle:** Track defect resolution through `open`, `in_progress`, `resolved`, and `closed`.

### 5.8 Analytics & Requirements Traceability Matrix (RTM)
1. **Dashboard Analytics:** Access visual metrics on requirement coverage, sprint progress, risk severity distributions, and QA pass rates.
2. **Interactive RTM:** Navigate to **Reports $\to$ Traceability Matrix**.
   - Review forward and backward links across Requirements, Tasks, Tests, and Bugs.
   - Identify traceability gaps (e.g., missing tests or open defects).
3. **Export & Print:**
   - Click **Export CSV** to download data for grading or external analysis.
   - Click **Print View** for an academic formatted printable document.

---

## 6. Faculty Evaluator Workflow

1. Log in with a designated **Faculty** account.
2. The Faculty Dashboard presents an overview of all enrolled student projects.
3. Click into any project to review:
   - RTM compliance score (ensuring all requirements have passed verification tests).
   - Sprint burndown and velocity consistency.
   - Risk register completeness and mitigation strategies.
   - Defect turnaround time.


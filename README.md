# TaskFlow — To-Do List Web Application with End-to-End DevOps CI/CD Pipeline

A complete, beginner-friendly **To-Do List Web Application** built with **Python, Flask, SQLite, HTML5, CSS3, and Vanilla JavaScript**, paired with a production-style **DevOps CI/CD pipeline** using **Pytest, Selenium, Postman, Bandit, Trivy, OWASP ZAP, SonarQube, Docker, Docker Compose, and GitHub Actions**.

---

## 1. Project Introduction

**TaskFlow** is a full-stack task management web application designed to demonstrate real-world DevOps practices end-to-end. Beyond implementing clean CRUD functionality and responsive UI separation between pending and completed tasks, the repository automates testing, code coverage, static application security testing (SAST), container vulnerability scanning, dynamic web scanning (DAST), code quality gates, and containerized deployment.

---

## 2. Problem Statement

Manual application builds, ad-hoc testing, and inconsistent runtime environments often cause "it works on my machine" failures, undetected security vulnerabilities, and broken deployments. Beginners learning software engineering need a practical, self-contained project that bridges full-stack development with automated testing, containerization, and CI/CD pipelines.

---

## 3. Project Objectives

- Build a clean, responsive To-Do List web app with persistent SQLite storage.
- Implement a RESTful JSON API (`GET`, `POST`, `PUT`, `DELETE`) with strict input validation.
- Cover all major software testing layers: Unit, Integration, API, Functional (Selenium), Regression, Smoke, Performance, Security, and Code Quality.
- Containerize the application with a non-root user, health checks, and persistent Docker volumes.
- Automate the entire build, test, security, and deployment verification lifecycle in GitHub Actions.

---

## 4. Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | HTML5, CSS3, JavaScript (ES6 Fetch API) |
| **Backend** | Python 3.12, Flask 3.1, Gunicorn |
| **Database** | SQLite 3 |
| **Testing** | Pytest, Flask Test Client, Selenium WebDriver, Requests, Locust, Postman |
| **Code Quality** | SonarQube, pytest-cov (XML & terminal coverage) |
| **Security (SAST / DAST / Container)** | Bandit, OWASP ZAP (Baseline), Trivy |
| **Containerization** | Docker, Docker Compose |
| **CI/CD & VCS** | Git, GitHub, GitHub Actions |

---

## 5. System Architecture

```text
+-------------------+       HTTP / JSON       +------------------------+
|   Web Browser /   | <---------------------> |   Flask + Gunicorn     |
|  Postman / Tests  |    GET/POST/PUT/DELETE  |  (app/routes.py)       |
+-------------------+                         +-----------+------------+
                                                          |
                                                          v
                                              +------------------------+
                                              |  Business Logic Layer  |
                                              |  (app/models.py)       |
                                              +-----------+------------+
                                                          |
                                                          v
                                              +------------------------+
                                              |   SQLite Database      |
                                              |  (/app/data/tasks.db)  |
                                              +------------------------+
```

### CI/CD Pipeline Flow

```text
Push / PR to main
  └── Job 1: ci-test-and-quality
        ├── Checkout & Python 3.12 Setup
        ├── Unit Tests -> Integration Tests -> API Tests
        ├── Regression & Performance Tests
        ├── Coverage Report (coverage.xml)
        ├── Bandit SAST Security Scan
        └── SonarQube Code Quality Analysis
  └── Job 2: docker-build-and-scan (requires Job 1)
        ├── Docker Build (todo-cicd-app)
        ├── Trivy Container Vulnerability Scan
        └── Save & Upload Image Artifact
  └── Job 3: deploy-and-verify (requires Job 1 & Job 2)
        ├── Load Scanned Docker Image
        ├── Deploy via Docker Compose
        ├── Wait for /health Endpoint
        ├── Post-Deploy Smoke Tests
        ├── Post-Deploy Selenium Functional Tests
        ├── Post-Deploy OWASP ZAP Baseline Scan
        └── Publish Pipeline Summary & Cleanup
```

---

## 6. Project Folder Structure

```text
Devops-Project/
├── app/
│   ├── __init__.py               # Flask application factory
│   ├── models.py                 # SQLite schema, validation, and CRUD logic
│   ├── routes.py                 # Web UI route, /health, and /api/tasks endpoints
│   ├── templates/
│   │   └── index.html            # Responsive UI template
│   └── static/
│       ├── css/
│       │   └── style.css         # Modern styling and modal layout
│       └── js/
│           └── script.js         # Client-side API calls and DOM updates
├── tests/
│   ├── conftest.py               # Shared Pytest fixtures
│   ├── test_unit.py              # Unit tests for models & validation
│   ├── test_integration.py       # Flask + SQLite integration tests
│   ├── test_api.py               # REST API contract & error handling tests
│   ├── test_functional.py        # Selenium end-to-end browser tests
│   ├── test_regression.py        # Regression tests for core workflows
│   ├── test_smoke.py             # Post-deployment smoke tests
│   ├── test_performance.py       # Concurrent load & latency test
│   └── locustfile.py             # Locust load testing scenario
├── postman/
│   └── todo_api_collection.json  # Postman v2.1 API test collection
├── .github/
│   └── workflows/
│       └── ci-cd.yml             # 13-stage GitHub Actions CI/CD pipeline
├── requirements.txt              # Production Python dependencies
├── requirements-dev.txt          # Testing, linting & security dependencies
├── pytest.ini                    # Pytest markers and configuration
├── Dockerfile                    # Non-root production container image
├── docker-compose.yml            # Container orchestration + SQLite volume
├── .dockerignore                 # Docker build context exclusions
├── .gitignore                    # Git exclusions
├── sonar-project.properties      # SonarQube configuration
├── run.py                        # Local application entry point
└── README.md                     # Project documentation
```

---

## 7. Application Features

1. **Add New Task** — Title (required, max 200 chars), description (optional, max 1000 chars), and priority (`low`, `medium`, `high`).
2. **Display All Tasks** — Live summary counters for Total, Pending, and Completed tasks.
3. **Separate Task Views** — Pending Tasks and Completed Tasks are displayed in dedicated columns.
4. **Edit Existing Task** — Modal editor to update title, description, and priority.
5. **Mark Task Completed / Pending** — One-click toggle moving tasks between Pending and Completed sections.
6. **Delete Task** — Permanently remove tasks from SQLite.
7. **Persistent Database** — Stored in SQLite (`data/tasks.db` locally or Docker volume `/app/data/tasks.db`).
8. **Health Endpoint** — `GET /health` verifies both app availability and SQLite connectivity.

---

## 8. Installation Instructions (Local)

### Prerequisites
- Python 3.12+
- Git
- Docker & Docker Compose (for containerized runs and Trivy/ZAP/SonarQube)
- Google Chrome or Microsoft Edge (optional, for running Selenium browser tests locally)

### Setup Virtual Environment

**Windows (PowerShell):**
```powershell
git clone https://github.com/SANDEEP-ROY2005/Devops-Project.git
cd Devops-Project
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
```

**macOS / Linux:**
```bash
git clone https://github.com/SANDEEP-ROY2005/Devops-Project.git
cd Devops-Project
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
```

---

## 9. How to Run Locally

```bash
python run.py
```

Open your browser at: **http://127.0.0.1:5000**

Health check URL: **http://127.0.0.1:5000/health**

---

## 10. How to Run Automated Tests

### Run Core Test Suites (Unit, Integration, API, Regression, Smoke, Performance)
```bash
pytest --ignore=tests/test_functional.py -v
```

### Run Individual Test Categories
```bash
# Unit tests
pytest tests/test_unit.py -v

# Integration tests
pytest tests/test_integration.py -v

# API tests
pytest tests/test_api.py -v

# Regression tests
pytest tests/test_regression.py -v

# Smoke tests (local test client)
pytest tests/test_smoke.py -v

# Smoke tests against a running server
APP_URL=http://127.0.0.1:5000 pytest tests/test_smoke.py -v

# Concurrent performance test
pytest tests/test_performance.py -v
```

### Run Selenium Functional Tests
```bash
# Automatically launches an isolated Flask server if APP_URL is unset
pytest tests/test_functional.py -v

# Or test against a running Docker container
APP_URL=http://127.0.0.1:5000 pytest tests/test_functional.py -v
```

### Run Locust Performance Load Test
1. Start the app (`python run.py` or `docker compose up -d`).
2. Run Locust:
   ```bash
   locust -f tests/locustfile.py --host=http://127.0.0.1:5000 --headless -u 10 -r 2 -t 15s
   ```

### Run Postman API Tests
1. Open **Postman** and click **Import**.
2. Select `postman/todo_api_collection.json`.
3. Ensure the app is running at `http://127.0.0.1:5000` (configured in the `baseUrl` collection variable).
4. Click **Run collection** to execute all 7 sequential API tests (Health, Create, Validation Error 400, List, Update/Complete, Delete, and 404 check).

---

## 11. Code Coverage Reports

Generate terminal and XML (`coverage.xml`) reports (used by SonarQube):
```bash
pytest tests/test_unit.py tests/test_integration.py tests/test_api.py tests/test_regression.py tests/test_smoke.py \
  --cov=app --cov-report=term-missing --cov-report=xml:coverage.xml
```

Generate an interactive HTML coverage report:
```bash
pytest --ignore=tests/test_functional.py --cov=app --cov-report=html
```
Then open `htmlcov/index.html` in your browser.

---

## 12. Docker & Local Deployment Instructions

> **Note:** GitHub-hosted runners deploy and verify the container on the CI runner VM. To deploy on your own machine, run Docker Compose locally using the commands below.

### Build and Start with Docker Compose
```bash
docker compose up -d --build
```

Verify the container is healthy:
```bash
docker compose ps
curl http://127.0.0.1:5000/health
```

Access the application at **http://127.0.0.1:5000**.

SQLite data is persisted in the named volume `todo_data` mounted at `/app/data` inside the container, so tasks survive container restarts (`docker compose restart`).

### Stop and Clean Up
```bash
# Stop containers while preserving SQLite data volume
docker compose down

# Stop containers AND delete the SQLite volume
docker compose down -v
```

### Standalone Docker Commands
```bash
docker build -t todo-cicd-app:latest .
docker run -d -p 5000:5000 -v todo_data:/app/data --name todo-app todo-cicd-app:latest
```

---

## 13. Security Scanning

### 1. Bandit (Python SAST)
```bash
bandit -r app -ll
```

### 2. Trivy (Docker Image Vulnerability Scan)
```bash
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock aquasec/trivy image --severity HIGH,CRITICAL todo-cicd-app:latest
```

### 3. OWASP ZAP Baseline Scan (DAST)
Ensure the container is running on port `5000`, then run:
```bash
docker run --rm --network host -v "${PWD}:/zap/wrk:rw" ghcr.io/zaproxy/zaproxy:stable zap-baseline.py -t http://127.0.0.1:5000 -r zap-report.html
```

---

## 14. SonarQube Integration

Configuration lives in `sonar-project.properties`.

### Run SonarQube Locally via Docker
```bash
docker run -d --name sonarqube -p 9000:9000 sonarqube:lts-community
```
1. Wait ~60 seconds, then open **http://localhost:9000** (default credentials: `admin` / `admin`, then update password).
2. Create a local project with key `SANDEEP-ROY2005_Devops-Project` and generate an analysis token.
3. Generate `coverage.xml` first, then run SonarScanner:
   ```bash
   docker run --rm --network host \
     -e SONAR_HOST_URL="http://localhost:9000" \
     -e SONAR_TOKEN="YOUR_LOCAL_SONAR_TOKEN" \
     -v "${PWD}:/usr/src" \
     sonarsource/sonar-scanner-cli
   ```

### Configure SonarQube in GitHub Actions
1. In your GitHub repository, navigate to **Settings -> Secrets and variables -> Actions**.
2. Add two repository secrets:
   - `SONAR_TOKEN`: Your SonarQube / SonarCloud authentication token.
   - `SONAR_HOST_URL`: Your reachable SonarQube server URL (e.g., `https://sonarcloud.io` or your hosted SonarQube URL).
3. When both secrets are set, Stage 7 in `.github/workflows/ci-cd.yml` runs automatically.

---

## 15. GitHub Repository & CI/CD Setup Guide

Follow these steps to push and run the pipeline on GitHub:

1. **Create a GitHub Repository**: Create `Devops-Project` under your GitHub account (`https://github.com/SANDEEP-ROY2005/Devops-Project.git`).
2. **Initialize Git** (skip if already initialized):
   ```bash
   git init -b main
   ```
3. **Connect Remote Repository**:
   ```bash
   git remote add origin https://github.com/SANDEEP-ROY2005/Devops-Project.git
   ```
   *(If `origin` already exists, update it with `git remote set-url origin https://github.com/SANDEEP-ROY2005/Devops-Project.git`.)*
4. **Add Project Files**:
   ```bash
   git add .
   ```
5. **Commit Changes**:
   ```bash
   git commit -m "feat: complete Flask To-Do app with automated tests and CI/CD pipeline"
   ```
6. **Push Code to GitHub**:
   ```bash
   git push -u origin main
   ```
7. **Configure Repository Secrets**: Add `SONAR_TOKEN` and `SONAR_HOST_URL` under **Settings -> Secrets and variables -> Actions** (optional if using a hosted SonarQube instance).
8. **Trigger the Pipeline**: Pushing to `main`, opening a Pull Request, or clicking **Run workflow** under the **Actions** tab triggers `.github/workflows/ci-cd.yml`.
9. **View Pipeline Logs**: Open **Actions -> CI/CD Pipeline - TaskFlow To-Do App -> click a workflow run** to inspect each job and download coverage, Bandit, Trivy, and OWASP ZAP artifacts.
10. **Fix Failed Pipeline Stages**: Read the failed step log, reproduce locally (`pytest`, `bandit -r app -ll`, or `docker build`), commit the fix, and push to `main` to re-trigger.

---

## 16. Screenshots

Add screenshots of your running app and CI/CD runs here after pushing:

- `docs/screenshots/app-ui.png` — TaskFlow Pending & Completed boards
- `docs/screenshots/github-actions.png` — Passing GitHub Actions workflow run
- `docs/screenshots/sonarqube.png` — SonarQube quality gate overview

---

## 17. Troubleshooting & Useful Commands

| Issue | Resolution |
| :--- | :--- |
| `Address already in use` on port 5000 | Set a custom port: `FLASK_PORT=5050 python run.py` or stop the conflicting process. |
| Selenium test skips locally | Install Google Chrome or Microsoft Edge; Selenium Manager automatically fetches the matching driver. |
| Docker permission error on Linux | Add user to docker group (`sudo usermod -aG docker $USER`) or use `sudo docker compose ...`. |
| SQLite database locked | Ensure only one local server instance writes to `data/tasks.db`, or use separate `DATABASE_PATH` values. |
| Trivy / ZAP fails in CI | Download `docker-build-artifacts` or `zap-security-report` from the Actions run summary to inspect exact findings. |

---

## 18. Future Enhancements.

- Due dates, reminders, and search/filtering by priority.
- User authentication (Flask-Login / JWT) for multi-user task lists.
- PostgreSQL support via environment configuration for cloud scaling.
- Automated CD push to Docker Hub / GitHub Container Registry (GHCR) and cloud deployment (Render, Railway, or AWS ECS).

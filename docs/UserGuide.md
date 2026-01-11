# SBOM Platform - User Guide

This detailed guide explains how to manage and use the SBOM Platform.

## 1. Application Management

### Starting the Application
To start both the backend and frontend components, run the start script from the project root:

```bash
./scripts/start-platform.sh
```

**What it does:**
1. Checks for running instances.
2. Starts the Python Backend (FastAPI) on port 8000.
3. Starts the Vue Frontend (Vite) on port 3000 (proxied to 8000).

### Stopping the Application
To gracefully stop all platform services:

```bash
./scripts/stop-platform.sh
```

**What it does:**
1. Finds the specific PIDs for the platform processes.
2. Terminates them safely.

## 2. Authentication
- **Default Credentials:**
  - Username: `admin`
  - Password: `admin`
- The application uses JWT (JSON Web Tokens) for security.
- Sessions persist via local storage until logout.

## 3. Features

### Dashboard
- **Overview:** View high-level metrics like Total Scans, Critical Vulnerabilities, and Overall Risk Score.
- **Risk Indicators:** Visual cues (Red/Yellow/Green) indicate the security posture.

### Scanner
- **Docker Scan:** Enter a Docker image tag (e.g., `nginx:latest`, `python:3.9`) to generate an SBOM and scan for known vulnerabilities.
- **Git Scan:** Enter a public Git repository URL.
- **File Upload:** Upload `package.json`, `requirements.txt`, or directory archives to analyze dependencies.

### Scan Details
- **Detailed Report:** Click "View Report" in History to see:
  - **Vulnerabilities:** Full list with CVE IDs, severity, and descriptions.
  - **SBOM:** Complete list of detected components and licenses.
  - **Metrics:** Average CVSS score and component counts.

### Policies
- View active security policies enforced by the platform (e.g., "Block Critical Vulnerabilities").

### History
- A searchable list of all past scans with their status and quick links to reports.

## 4. Troubleshooting
- **Logs:** Check `backend/backend.log` or `frontend/frontend.log` (if applicable) for errors.
- **Port Conflicts:** Ensure ports 8000 and 3000 are free.

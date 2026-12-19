# Student Management System

A React and Flask application for managing student records, courses, and
academic information.

## Development setup

Prerequisites: Python 3.11+, Node.js 20+, and npm.

### Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python run.py
```

The health endpoint is available at `http://localhost:5000/api/v1/health`.

### Frontend

In another terminal:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Open the Vite URL shown in the terminal. The starter page reports whether it
can reach the backend.

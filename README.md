# ResumeForge AI 🚀

ResumeForge AI is an AI-powered resume tailoring platform that analyzes resumes against target job descriptions, calculates transparent ATS scores, identifies skill gaps, and generates truthful, job-specific resume suggestions without fabricating experience or skills.

---

## Technical Architecture (Modular Monolith)

- **Backend**: FastAPI (Python 3.11+), Pydantic v2, PyMuPDF (`fitz`), `python-docx`, SQLAlchemy, Gemini API with LLM Provider Abstraction.
- **Frontend**: React 18, Vite, Tailwind CSS, Lucide React, Axios, Framer Motion.

```
resume-forge-ai/
├── backend/            # FastAPI Modular Monolith (api, agents, services, prompts, schemas, core, utils)
└── frontend/           # Vite + React 18 SaaS Frontend Application
```

---

## Local Setup & Development Guide

### Prerequisites
- **Python**: 3.10+
- **Node.js**: 18+ & `npm`

---

### Step 1: Running the FastAPI Backend

1. Navigate to the `backend` directory:
   ```bash
   cd backend
   ```

2. Create and activate a Python virtual environment:
   - **Windows (PowerShell)**:
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   - **macOS/Linux**:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure Environment Variables:
   Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

5. Start the FastAPI development server:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```
   The backend API will be available at: `http://127.0.0.1:8000`
   Interactive API docs (Swagger): `http://127.0.0.1:8000/docs`

---

### Step 2: Running the React Frontend

1. Open a new terminal window and navigate to the `frontend` directory:
   ```bash
   cd frontend
   ```

2. Install Node.js packages:
   ```bash
   npm install
   ```

3. Start the Vite development server:
   ```bash
   npm run dev
   ```
   The frontend application will be live at: `http://localhost:5173`

---

## Core API Endpoints (Phase 1 Implemented)

- `GET /api/health` - Verify backend system status.
- `POST /api/resumes/upload` - Upload PDF/DOCX resume file, extract text content & metadata.
- `GET /api/resumes/{resume_id}` - Retrieve details of an uploaded resume.

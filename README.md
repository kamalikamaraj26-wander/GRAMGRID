# GRAMGRID AI
AI-Powered Smart Rural Governance & Environmental Monitoring Platform for Unnat Bharat Abhiyan.

This repository is a runnable academic-demo foundation with real authentication, role-aware complaint workflows, task assignment, asset registry, integration health reporting, multilingual UI scaffolding, and an offline-capable PWA shell.

**Important:** External Gemini, Earth Engine, NASA FIRMS, SMS and WhatsApp services are reported as `NOT CONFIGURED` until credentials and a real connection test are supplied. Sample records are explicitly `DEMO DATA`. Do not use demo credentials or SQLite for production.

## Stack
- Frontend: React, Vite, TypeScript, Tailwind CSS, React Router, Axios, Recharts, React Leaflet, i18next, PWA
- Backend: FastAPI, SQLAlchemy, Pydantic, JWT, passlib
- Database: SQLite by default; PostgreSQL via `DATABASE_URL`
- Deployment: Docker Compose

## Quick start (VS Code)
Requirements: Python 3.11+, Node.js 20+, npm.

### 1. Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```
API docs: http://127.0.0.1:8000/docs

### 2. Frontend (new terminal)
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```
Open http://localhost:5173

### Demo accounts
Run `python -m app.seed` from `backend` after installing dependencies:
- Admin: `admin@gramgrid.demo` / `DemoAdmin123!`
- Worker: `worker1@gramgrid.demo` / `DemoWorker123!`
- Villager: `villager@gramgrid.demo` / `DemoVillager123!`

These are demonstration-only credentials. Change/remove them before deployment.

## Environment configuration
See `backend/.env.example`. Set a long random `SECRET_KEY`; configure PostgreSQL and integrations only on the server. Never commit `.env` or API credentials.

## Current implementation boundary
Implemented in this foundation: registration/login, JWT-protected identity, role-aware complaint creation/listing, admin assignment, worker task status updates, asset list/create, health/integration status, frontend role dashboards, language selector, PWA service worker, and tests.

The following are extension points, not falsely represented as live: Gemini image analysis, Earth Engine products, NASA FIRMS, WhatsApp/SMS delivery, production voice transcription, QR scanning/camera, robust background sync, full GIS boundary overlays, refresh-token rotation, and production-grade object storage. Their health status remains `NOT CONFIGURED` or `DEMO DATA` until implemented and verified with credentials/data.

## Tests
```bash
cd backend
pytest
```

## Production checklist
- PostgreSQL, HTTPS, reverse proxy, backups and persistent private file storage
- Replace demo secret; configure CORS for exact frontend origin
- Add Alembic migrations before schema evolution
- Configure real provider credentials and verify live health checks
- Add rate limiting, malware scanning, retention policy, consent records and security review
- Test Android PWA install/offline flows on target devices
- Verify village boundaries and coordinates from authoritative sources before enabling live maps

## Project structure
```text
gramgrid-ai/
  backend/app/       FastAPI application, models, schemas, routes
  backend/tests/     API tests
  frontend/src/      React application, pages, i18n, API client
  frontend/public/   PWA manifest and service worker
  docker-compose.yml
```

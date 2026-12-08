# Deployment Guide — KisanMitra AI

## 1. Database Setup (PostgreSQL for Production)
Local development defaults to persistent SQLite (`sqlite:///./kisanmitra.db`). For production PostgreSQL:
1. Install `psycopg[binary]` (`pip install "psycopg[binary]>=3.2.0"`).
2. Create a PostgreSQL database `kisanmitra`.
3. Set `DATABASE_URL` in `backend/.env`:
   ```
   DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@YOUR_HOST:5432/kisanmitra
   ```
   SQLAlchemy automatically creates all tables and seeds the demo account on startup.

## 2. Obtaining Optional External API Keys
- **Google Gemini API (`GEMINI_API_KEY`)**:
  1. Visit [Google AI Studio](https://aistudio.google.com/apikey).
  2. Create an API key and set `GEMINI_API_KEY=...` in `backend/.env`.
- **Agmarknet Mandi API (`DATA_GOV_API_KEY`)**:
  1. Register for free at [data.gov.in](https://data.gov.in/).
  2. Generate an API key from your profile and set `DATA_GOV_API_KEY=...` in `backend/.env`.
- **Weather API**: Uses [Open-Meteo](https://open-meteo.com/) directly—no API key required.

## 3. Deploying the Backend (FastAPI)
Deploy `backend/` to Render, Railway, or Google Cloud Run:
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```
Ensure `CORS_ORIGINS` includes your deployed frontend URL (e.g., `https://kisanmitra.vercel.app`).

## 4. Deploying the Frontend (React + Vite)
Build static production assets:
```bash
cd frontend
npm install
npm run build
```
Deploy `frontend/dist` to Vercel, Netlify, or serve via Nginx with `/api` and `/uploads` proxied to the FastAPI backend.

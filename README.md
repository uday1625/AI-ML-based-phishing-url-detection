# SIH25159 Phishing URL Detection

This repository contains a full-stack phishing URL detection project for Smart India Hackathon 2025. It includes a FastAPI backend, a machine learning model pipeline, and a React frontend dashboard.

## Project Structure

- `backend/` – ML model API, feature extraction, database, and training scripts
- `frontend/` – React + Vite app for visualization and user interaction
- `datasets/` – raw and processed data sources
- `notebooks/` – exploratory analysis and training notebooks
- `tests/` – backend test suite

## Tech Stack

- Backend: Python, FastAPI, Scikit-learn, SQLAlchemy
- Frontend: React, Vite, Axios
- ML: Random Forest / XGBoost style model pipeline

## Quick Start

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Notes

- The model file under `backend/models/` is generated after training.
- Update model paths in `backend/app/config.py` if needed.
- Test the API using `/docs` once the backend is running.

# Job Feed Starter

A mobile-first fresher jobs frontend with a FastAPI backend.

## Run the backend

```bash
pip install -r backend/requirements.txt
python backend/app.py
```

The API runs at `http://localhost:8000`; the jobs endpoint is `GET /jobs`.

## Run the frontend

```bash
cd frontend
npm install
npx vite
```

The Vite app runs at `http://localhost:5173`. Copy `.env.example` to `.env.local` and set `VITE_API_BASE_URL` to the deployed or local FastAPI URL.

## Test

```bash
python -m pytest -q
```

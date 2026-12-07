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

## Deploy on Vercel

Deploy the backend and frontend as separate Vercel projects:

1. **Backend:** import this repository as a Vercel project. Keep the Root Directory at the repository root (`.`), leave the output directory unset, and let Vercel detect the FastAPI app from `pyproject.toml`. The root `requirements.txt` installs its Python dependencies.
2. **Frontend:** create another Vercel project from the same repository and set its Root Directory to `frontend`. Use `npx vite build` as the build command and `dist` as the output directory.
3. In the frontend project's environment variables, set `VITE_API_BASE_URL` to the backend deployment URL, for example `https://your-backend.vercel.app`, then redeploy the frontend.

The backend allows requests from Vercel-hosted frontend origins and serves `GET /jobs` with the jobs data bundled from `data/jobs.json`.

`GET /jobs` is limited to 10 requests per client IP in a rolling 60-second window. This uses in-memory storage, so on Vercel limits apply per warm serverless instance and reset when an instance restarts; use a shared store for a strict global limit.

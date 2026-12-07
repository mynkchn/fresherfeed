from collections import deque
from math import ceil
from pathlib import Path
import sys
from threading import Lock
from time import monotonic

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from typing import TypedDict, List

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jobfeed.feed import load, search as search_jobs
from logger import GetLogger


logger = GetLogger()
log = logger.getLog()

JOB_RATE_LIMIT = 10
JOB_RATE_WINDOW_SECONDS = 60
_job_request_times: dict[str, deque[float]] = {}
_rate_limit_lock = Lock()
_next_rate_limit_prune = 0.0


def enforce_jobs_rate_limit(request: Request) -> None:
    global _next_rate_limit_prune

    forwarded_for = request.headers.get("x-forwarded-for", "")
    client_ip = forwarded_for.split(",", 1)[0].strip()
    if not client_ip and request.client is not None:
        client_ip = request.client.host
    client_ip = client_ip or "unknown"
    now = monotonic()
    cutoff = now - JOB_RATE_WINDOW_SECONDS

    with _rate_limit_lock:
        if now >= _next_rate_limit_prune:
            for ip, timestamps in list(_job_request_times.items()):
                while timestamps and timestamps[0] <= cutoff:
                    timestamps.popleft()
                if not timestamps:
                    del _job_request_times[ip]
            _next_rate_limit_prune = now + JOB_RATE_WINDOW_SECONDS

        timestamps = _job_request_times.setdefault(client_ip, deque())
        while timestamps and timestamps[0] <= cutoff:
            timestamps.popleft()

        if len(timestamps) >= JOB_RATE_LIMIT:
            retry_after = max(1, ceil(timestamps[0] + JOB_RATE_WINDOW_SECONDS - now))
            raise HTTPException(
                status_code=429,
                detail="Rate limit exceeded. Try again later.",
                headers={"Retry-After": str(retry_after)},
            )

        timestamps.append(now)


class Job(TypedDict):
    id : str
    title : str
    company : str
    city : str
    experience : str
    posted_on : str
    url : str
    

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)

@app.get("/")
def root() -> dict:
    return {
        "apiV1":"Helps you to search for the jobs based on city, role_contains and fresher or experienced.",
        "endpoint":"/jobs, params = [city : str , role_contains : str , fresher_only : bool]",
        "health" : "ok"
    }

@app.get("/jobs", dependencies=[Depends(enforce_jobs_rate_limit)])
def search_jobs_endpoint(city: str = "", q: str = "", role_contains: str = "", fresher_only: bool = True) -> List[Job]:
    role = q or role_contains
    return search_jobs(load(), city=city, role_contains=role, fresher_only=fresher_only)
    
    

if __name__ == "__main__":
    uvicorn.run(app,host = "localhost",port = 8000)
from pathlib import Path
import sys

from fastapi import FastAPI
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

@app.get("/jobs")
def search_jobs_endpoint(city: str = "", q: str = "", role_contains: str = "", fresher_only: bool = True) -> List[Job]:
    role = q if q is not None else role_contains
    return search_jobs(load(), city=city, role_contains=role, fresher_only=fresher_only)
    
    

if __name__ == "__main__":
    uvicorn.run(app,host = "localhost",port = 8000)
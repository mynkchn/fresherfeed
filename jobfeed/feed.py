"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re
from pathlib import Path

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}

def load(path=None):
    if path is None:
        path = Path(__file__).resolve().parent.parent / "data" / "jobs.json"
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    if city is None:
        return ""
    c = city.strip().lower()
    return CITY_ALIASES.get(c, c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if experience is None:
        return None
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return int(min(nums, key=int)) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (
            str(j.get("company", "")).strip().lower(),
            str(j.get("title", "")).strip().lower(),
            normalize_city(j.get("city", "")).lower(),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs and return them with normalized cities, newest first."""
    city_key = normalize_city(city).lower() if city else None
    role_key = role_contains.strip().lower() if role_contains else None
    results = []

    for job in fresher_feed(jobs) if fresher_only else dedupe(jobs):
        result = dict(job)
        result["city"] = normalize_city(job.get("city", ""))
        if city_key and result["city"].lower() != city_key:
            continue
        if role_key:
            searchable = f"{job.get('title', '')} {job.get('company', '')}".lower()
            if role_key not in searchable:
                continue
        results.append(result)

    return sorted(results, key=lambda job: str(job.get("posted_on", "")), reverse=True)

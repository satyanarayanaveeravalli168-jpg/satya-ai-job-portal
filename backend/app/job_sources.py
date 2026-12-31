"""Read-only adapters for publicly exposed employer career-board APIs.
Configure GREENHOUSE_BOARDS as comma-separated company:board_token pairs
and LEVER_SITES as comma-separated Lever site slugs. Never scrape job aggregators.
"""
import json
import os
import re
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

def _get_json(url):
    req = Request(url, headers={"Accept": "application/json", "User-Agent": "SatyaAIJobPortal/1.0"})
    with urlopen(req, timeout=8) as response:
        return json.loads(response.read().decode("utf-8"))

def _greenhouse():
    results = []
    for item in os.getenv("GREENHOUSE_BOARDS", "").split(","):
        item = item.strip()
        if not item:
            continue
        company, sep, token = item.partition(":")
        token = token.strip() if sep else company
        company = company.strip() if sep else token
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,100}", token):
            continue
        try:
            payload = _get_json(f"https://boards-api.greenhouse.io/v1/boards/{token}/jobs?content=true")
            for job in payload.get("jobs", []):
                location = (job.get("location") or {}).get("name") or "Not specified"
                results.append({
                    "title": job.get("title") or "Untitled role",
                    "company": company,
                    "location": location,
                    "source": "Greenhouse public career API",
                    "skills": "",
                    "url": job.get("absolute_url") or "",
                    "description": re.sub(r"<[^>]+>", " ", job.get("content") or "")[:5000],
                })
        except (HTTPError, URLError, TimeoutError, ValueError):
            continue
    return results

def _lever():
    results = []
    for site in os.getenv("LEVER_SITES", "").split(","):
        site = site.strip()
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,100}", site):
            continue
        for region in ("", "?"):
            try:
                payload = _get_json(f"https://api.lever.co/v0/postings/{site}?mode=json")
                for job in payload if isinstance(payload, list) else []:
                    categories = job.get("categories") or {}
                    location = categories.get("location") or "Not specified"
                    results.append({
                        "title": job.get("text") or "Untitled role",
                        "company": site,
                        "location": location,
                        "source": "Lever public postings API",
                        "skills": ", ".join(x for x in [categories.get("team"), categories.get("department")] if x),
                        "url": job.get("hostedUrl") or job.get("applyUrl") or "",
                        "description": (job.get("descriptionPlain") or "")[:5000],
                    })
                break
            except (HTTPError, URLError, TimeoutError, ValueError):
                break
    return results

def fetch_public_jobs(query=None):
    jobs = _greenhouse() + _lever()
    seen = set()
    unique = []
    for job in jobs:
        url = job.get("url")
        if not url or url in seen:
            continue
        seen.add(url)
        if query and query.lower() not in " ".join(str(v) for v in job.values()).lower():
            continue
        unique.append(job)
    return unique

def configured_sources():
    gh = [x.strip() for x in os.getenv("GREENHOUSE_BOARDS", "").split(",") if x.strip()]
    lv = [x.strip() for x in os.getenv("LEVER_SITES", "").split(",") if x.strip()]
    return {"greenhouse_boards": len(gh), "lever_sites": len(lv)}

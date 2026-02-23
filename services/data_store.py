import json
import os
import uuid
from datetime import datetime

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
JOBS_FILE = os.path.join(DATA_DIR, "jobs.json")
ANALYSES_FILE = os.path.join(DATA_DIR, "analyses.json")


def _read_json(path):
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# --- Jobs ---

def save_job(job_data):
    jobs = _read_json(JOBS_FILE)
    job_id = str(uuid.uuid4())[:8]
    job_data["id"] = job_id
    job_data["created_at"] = datetime.now().isoformat()
    jobs[job_id] = job_data
    _write_json(JOBS_FILE, jobs)
    return job_id


def get_job(job_id):
    jobs = _read_json(JOBS_FILE)
    return jobs.get(job_id)


def get_all_jobs():
    jobs = _read_json(JOBS_FILE)
    return list(jobs.values())


def update_job(job_id, job_data):
    jobs = _read_json(JOBS_FILE)
    if job_id in jobs:
        job_data["id"] = job_id
        job_data["updated_at"] = datetime.now().isoformat()
        if "created_at" in jobs[job_id]:
            job_data["created_at"] = jobs[job_id]["created_at"]
        jobs[job_id] = job_data
        _write_json(JOBS_FILE, jobs)
        return True
    return False


def delete_job(job_id):
    jobs = _read_json(JOBS_FILE)
    if job_id in jobs:
        del jobs[job_id]
        _write_json(JOBS_FILE, jobs)
        return True
    return False


# --- Analyses ---

def save_analysis(analysis_data):
    analyses = _read_json(ANALYSES_FILE)
    if "id" in analysis_data and analysis_data["id"] in analyses:
        analysis_id = analysis_data["id"]
        analysis_data["updated_at"] = datetime.now().isoformat()
        analyses[analysis_id] = analysis_data
    else:
        analysis_id = str(uuid.uuid4())[:8]
        analysis_data["id"] = analysis_id
        analysis_data["created_at"] = datetime.now().isoformat()
        analyses[analysis_id] = analysis_data
    _write_json(ANALYSES_FILE, analyses)
    return analysis_id


def delete_analysis(analysis_id):
    analyses = _read_json(ANALYSES_FILE)
    if analysis_id in analyses:
        del analyses[analysis_id]
        _write_json(ANALYSES_FILE, analyses)
        return True
    return False


def get_analysis(analysis_id):
    analyses = _read_json(ANALYSES_FILE)
    return analyses.get(analysis_id)


def get_analyses_for_job(job_id):
    analyses = _read_json(ANALYSES_FILE)
    return [a for a in analyses.values() if a.get("job_id") == job_id]


def get_all_analyses():
    analyses = _read_json(ANALYSES_FILE)
    return list(analyses.values())

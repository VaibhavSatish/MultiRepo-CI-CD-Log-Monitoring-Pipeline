from datetime import datetime
from typing import List
from fastapi import FastAPI, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from db import init_db, get_db, Repo, JobRun
from github_webhooks import router as webhook_router

app = FastAPI(title="RepoPulse API")


@app.on_event("startup")
def on_startup():
    init_db()


class SyncPayload(BaseModel):
    name: str
    github_url: str = ""
    branch: str = "main"
    ahead_count: int = 0
    behind_count: int = 0
    uncommitted_files: int = 0
    dirty_files: List[str] = []
    is_cloned: bool = False

@app.get("/")
def health():
    return {"status": "ok"}


@app.post("/agent/sync")
def sync_repo(payload: SyncPayload, db: Session = Depends(get_db)):
    repo = db.query(Repo).filter(Repo.name == payload.name).first()
    if not repo:
        repo = Repo(name=payload.name)
        db.add(repo)

    repo.github_url = payload.github_url
    repo.branch = payload.branch
    repo.ahead_count = payload.ahead_count
    repo.behind_count = payload.behind_count
    repo.uncommitted_files = payload.uncommitted_files
    repo.dirty_files = payload.dirty_files
    repo.last_synced_at = datetime.utcnow()
    repo.is_cloned = payload.is_cloned

    db.commit()
    db.refresh(repo)
    return {"status": "synced", "repo": repo.name}


@app.get("/repos")
def list_repos(db: Session = Depends(get_db)):
    repos = db.query(Repo).order_by(Repo.name).all()
    return [
        {
            "id": r.id,
            "name": r.name,
            "github_url": r.github_url,
            "branch": r.branch,
            "ahead_count": r.ahead_count,
            "behind_count": r.behind_count,
            "uncommitted_files": r.uncommitted_files,
            "dirty_files": r.dirty_files,
            "last_synced_at": r.last_synced_at,
        }
        for r in repos
    ]

app.include_router(webhook_router)


@app.get("/runs")
def list_runs(repo_name: str | None = None, db: Session = Depends(get_db)):
    q = db.query(JobRun).order_by(JobRun.created_at.desc())
    if repo_name:
        q = q.filter(JobRun.repo_name == repo_name)
    return q.limit(50).all()
import hmac
import hashlib
import os
from fastapi import APIRouter, Request, Header, HTTPException, BackgroundTasks, Depends
from sqlalchemy.orm import Session

from db import get_db, JobRun
from runner import run_job_in_docker

router = APIRouter(prefix="/webhooks", tags=["webhooks"])
WEBHOOK_SECRET = os.getenv("GITHUB_WEBHOOK_SECRET", "")


def verify_signature(payload_body: bytes, signature_header: str | None) -> None:
    if not WEBHOOK_SECRET:
        raise HTTPException(status_code=500, detail="GITHUB_WEBHOOK_SECRET not configured")
    if not signature_header or not signature_header.startswith("sha256="):
        raise HTTPException(status_code=403, detail="Missing or invalid signature header")

    expected = "sha256=" + hmac.new(
        WEBHOOK_SECRET.encode("utf-8"),
        payload_body,
        hashlib.sha256,
    ).hexdigest()

    if not hmac.compare_digest(expected, signature_header):
        raise HTTPException(status_code=403, detail="Invalid signature")


@router.post("/github")
async def github_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    x_github_event: str = Header(default=""),
    x_hub_signature_256: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    body = await request.body()
    verify_signature(body, x_hub_signature_256)

    if x_github_event == "ping":
        return {"status": "pong"}

    if x_github_event != "push":
        return {"status": "ignored", "event": x_github_event}

    payload = await request.json()
    repo_name = payload["repository"]["name"]
    clone_url = payload["repository"]["clone_url"]
    branch = payload.get("ref", "refs/heads/main").split("/")[-1]
    commit_sha = payload.get("after", "unknown")[:7]

    job = JobRun(
        repo_name=repo_name,
        commit_sha=commit_sha,
        branch=branch,
        status="queued",
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    background_tasks.add_task(run_job_in_docker, job.id, clone_url, branch, commit_sha)

    return {"status": "queued", "job_id": job.id, "repo": repo_name, "commit": commit_sha}
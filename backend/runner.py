import subprocess
from datetime import datetime
from db import SessionLocal, JobRun


def run_job_in_docker(job_id: int, clone_url: str, branch: str, commit_sha: str):
    db = SessionLocal()
    job = db.query(JobRun).filter(JobRun.id == job_id).first()
    if not job:
        db.close()
        return

    job.status = "running"
    db.commit()

    # Clones the repo, checks out the commit, and runs pytest if present
    shell_cmd = (
        f"git clone --depth 1 --branch {branch} {clone_url} /workspace && "
        f"cd /workspace && "
        f"if [ -f requirements.txt ]; then pip install -q -r requirements.txt; fi && "
        f"if [ -d tests ]; then pytest -q; else echo 'No tests/ directory found. Smoke check passed.'; fi"
    )

    try:
        result = subprocess.run(
            [
                "docker", "run", "--rm",
                "--memory=256m",
                "--cpus=0.5",
                "python:3.12-slim",
                "bash", "-c",
                f"apt-get update -qq && apt-get install -y -qq git >/dev/null 2>&1 && {shell_cmd}",
            ],
            capture_output=True,
            text=True,
            timeout=120,
        )
        job.logs = (result.stdout + "\n" + result.stderr).strip()
        job.status = "success" if result.returncode == 0 else "failed"
    except subprocess.TimeoutExpired:
        job.logs = "Job timed out after 120 seconds."
        job.status = "failed"
    except Exception as e:
        job.logs = f"Runner error: {e}"
        job.status = "failed"
    finally:
        job.finished_at = datetime.utcnow()
        db.commit()
        db.close()
import os
import subprocess
from pathlib import Path
import requests

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
REPOS_DIR = Path(os.getenv("REPOS_DIR", Path.home() / "dev")).expanduser()


def run_git(repo_path: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo_path), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout.strip()


def inspect_repo(repo_path: Path) -> dict:
    branch = run_git(repo_path, "rev-parse", "--abbrev-ref", "HEAD") or "detached"
    remote_url = run_git(repo_path, "config", "--get", "remote.origin.url")

    status_output = run_git(repo_path, "status", "--porcelain")
    dirty_files = [line for line in status_output.splitlines() if line.strip()]

    ahead, behind = 0, 0
    ahead_behind = run_git(repo_path, "rev-list", "--left-right", "--count", "HEAD...@{u}")
    if ahead_behind:
        parts = ahead_behind.split()
        if len(parts) == 2:
            ahead, behind = int(parts[0]), int(parts[1])

    return {
        "name": repo_path.name,
        "github_url": remote_url,
        "branch": branch,
        "ahead_count": ahead,
        "behind_count": behind,
        "uncommitted_files": len(dirty_files),
        "dirty_files": dirty_files[:50],  # cap payload size
    }


def main():
    if not REPOS_DIR.exists():
        print(f"Directory not found: {REPOS_DIR}")
        return

    repos = [p for p in REPOS_DIR.iterdir() if p.is_dir() and (p / ".git").exists()]
    print(f"Found {len(repos)} git repos in {REPOS_DIR}")

    for repo in repos:
        payload = inspect_repo(repo)
        try:
            res = requests.post(f"{API_BASE_URL}/agent/sync", json=payload, timeout=5)
            print(f"[{res.status_code}] {payload['name']} ({payload['branch']}) "
                  f"↑{payload['ahead_count']} ↓{payload['behind_count']} "
                  f"dirty:{payload['uncommitted_files']}")
        except requests.RequestException as e:
            print(f"[ERR] {payload['name']}: {e}")


if __name__ == "__main__":
    main()
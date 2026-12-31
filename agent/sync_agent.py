import os
import subprocess
from pathlib import Path
from dotenv import load_dotenv
import requests

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

_raw_repos_dir = os.getenv("REPOS_DIR")
if not _raw_repos_dir:
    raise RuntimeError("REPOS_DIR is not set in the root .env file")

_repos_path = Path(_raw_repos_dir).expanduser()
REPOS_DIR = _repos_path if _repos_path.is_absolute() else (ROOT_DIR / _repos_path).resolve()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
REPOS_DIR = Path(os.getenv("REPOS_DIR")).expanduser()
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")


def run_git(repo_path: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo_path), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout.strip()


def fetch_github_repos() -> dict[str, dict]:
    if not GITHUB_TOKEN:
        print("No GITHUB_TOKEN set; skipping remote GitHub fetch.")
        return {}

    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
    }
    repos: dict[str, dict] = {}
    page = 1

    while True:
        try:
            res = requests.get(
                "https://api.github.com/user/repos",
                headers=headers,
                params={"per_page": 100, "page": page, "sort": "updated"},
                timeout=10,
            )
            res.raise_for_status()
            batch = res.json()
        except requests.RequestException as e:
            print(f"[ERR] GitHub API failed: {e}")
            break

        if not batch:
            break

        for r in batch:
            name = r["name"]
            repos[name] = {
                "name": name,
                "github_url": r["html_url"],
                "branch": r["default_branch"],
                "ahead_count": 0,
                "behind_count": 0,
                "uncommitted_files": 0,
                "dirty_files": [],
                "is_cloned": False,
            }
        page += 1

    print(f"Found {len(repos)} repos on GitHub")
    return repos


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
        "is_cloned": True,
    }


def main():
    # 1. Start with all GitHub repos (remote-only by default)
    all_repos = fetch_github_repos()

    # 2. Overlay local git status for any repos cloned in REPOS_DIR
    if REPOS_DIR.exists():
        local_repos = [p for p in REPOS_DIR.iterdir() if p.is_dir() and (p / ".git").exists()]
        print(f"Found {len(local_repos)} local git repos in {REPOS_DIR}")

        for repo in local_repos:
            local_data = inspect_repo(repo)
            name = local_data["name"]
            if name in all_repos:
                # Keep the clean HTTPS GitHub URL if local remote is SSH
                local_data["github_url"] = all_repos[name]["github_url"]
            all_repos[name] = local_data
    else:
        print(f"Local directory not found: {REPOS_DIR} (syncing remote repos only)")

    # 3. Push merged results to RepoPulse backend
    for name, payload in all_repos.items():
        try:
            res = requests.post(f"{API_BASE_URL}/agent/sync", json=payload, timeout=5)
            tag = "local" if payload["is_cloned"] else "remote"
            print(
                f"[{res.status_code}] [{tag}] {name} ({payload['branch']}) "
                f"↑{payload['ahead_count']} ↓{payload['behind_count']} "
                f"dirty:{payload['uncommitted_files']}"
            )
        except requests.RequestException as e:
            print(f"[ERR] {name}: {e}")


if __name__ == "__main__":
    main()
import type { Repo, JobRun } from "./types";

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || "/api";

export async function fetchRepos(): Promise<Repo[]> {
  const res = await fetch(`${BASE_URL}/repos`);
  if (!res.ok) throw new Error(`Failed to fetch repos (${res.status})`);
  return res.json();
}

export async function fetchRuns(repoName?: string): Promise<JobRun[]> {
  const query = repoName ? `?repo_name=${encodeURIComponent(repoName)}` : "";
  const res = await fetch(`${BASE_URL}/runs${query}`);
  if (!res.ok) throw new Error(`Failed to fetch runs (${res.status})`);
  return res.json();
}
export interface Repo {
  id: number;
  name: string;
  github_url: string | null;
  branch: string | null;
  ahead_count: number;
  behind_count: number;
  uncommitted_files: number;
  dirty_files: string[];
  last_synced_at: string | null;
}

export interface JobRun {
  id: number;
  repo_name: string;
  commit_sha: string;
  branch: string;
  status: "queued" | "running" | "success" | "failed";
  logs: string;
  created_at: string;
  finished_at?: string | null;
}
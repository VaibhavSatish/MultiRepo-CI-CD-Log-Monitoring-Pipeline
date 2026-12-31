"use client";

import { useEffect, useState, useMemo } from "react";
import {
  GitBranch,
  RefreshCw,
  Search,
  CheckCircle2,
  XCircle,
  Clock,
  Terminal,
  FolderGit2,
  Cloud,
  AlertTriangle,
} from "lucide-react";
import { fetchRepos, fetchRuns } from "@/api";
import type { Repo, JobRun } from "@/types";

export default function Home() {
  const [repos, setRepos] = useState<Repo[]>([]);
  const [runs, setRuns] = useState<JobRun[]>([]);
  const [tab, setTab] = useState<"repos" | "runs">("repos");
  const [search, setSearch] = useState("");
  const [selectedRun, setSelectedRun] = useState<JobRun | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [repoData, runData] = await Promise.all([
        fetchRepos(),
        fetchRuns().catch(() => []),
      ]);
      setRepos(repoData);
      setRuns(runData);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to reach RepoMonitor API");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const filteredRepos = useMemo(() => {
    const q = search.toLowerCase();
    return repos.filter(
      (r) =>
        r.name.toLowerCase().includes(q) ||
        (r.branch ?? "").toLowerCase().includes(q)
    );
  }, [repos, search]);

  const stats = useMemo(() => {
  const synced = repos.filter(
    (r) => r.ahead_count === 0 && r.behind_count === 0 && r.uncommitted_files === 0
  ).length;
  const dirty = repos.filter((r) => r.uncommitted_files > 0).length;
  const outOfSync = repos.filter(
    (r) => r.ahead_count > 0 || r.behind_count > 0
  ).length;
  return { total: repos.length, synced, outOfSync, dirty };
}, [repos]);

  const statusBadge = (status: JobRun["status"]) => {
    switch (status) {
      case "success":
        return (
          <span className="inline-flex items-center gap-1 rounded-full bg-emerald-500/15 px-2.5 py-0.5 text-xs font-medium text-emerald-400">
            <CheckCircle2 className="h-3.5 w-3.5" /> success
          </span>
        );
      case "failed":
        return (
          <span className="inline-flex items-center gap-1 rounded-full bg-rose-500/15 px-2.5 py-0.5 text-xs font-medium text-rose-400">
            <XCircle className="h-3.5 w-3.5" /> failed
          </span>
        );
      case "running":
        return (
          <span className="inline-flex items-center gap-1 rounded-full bg-sky-500/15 px-2.5 py-0.5 text-xs font-medium text-sky-400">
            <RefreshCw className="h-3.5 w-3.5 animate-spin" /> running
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center gap-1 rounded-full bg-amber-500/15 px-2.5 py-0.5 text-xs font-medium text-amber-400">
            <Clock className="h-3.5 w-3.5" /> queued
          </span>
        );
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <header className="border-b border-slate-800 bg-slate-900/60 backdrop-blur">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-indigo-500/20 text-indigo-400 ring-1 ring-indigo-500/30">
              <FolderGit2 className="h-5 w-5" />
            </div>
            <div>
              <h1 className="text-lg font-semibold tracking-tight">RepoMonitor</h1>
              <p className="text-xs text-slate-400">
                Local & Remote Repository Control Plane
              </p>
            </div>
          </div>

          <button
            onClick={loadData}
            className="inline-flex items-center gap-2 rounded-lg border border-slate-700 bg-slate-800 px-3.5 py-2 text-sm font-medium text-slate-200 transition hover:bg-slate-700"
          >
            <RefreshCw className={`h-4 w-4 ${loading ? "animate-spin" : ""}`} />
            Refresh
          </button>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-6 py-8">
        {error && (
          <div className="mb-6 flex items-center gap-2 rounded-lg border border-rose-500/30 bg-rose-500/10 px-4 py-3 text-sm text-rose-300">
            <AlertTriangle className="h-4 w-4 shrink-0" />
            <span>
              {error}. Make sure the FastAPI backend is running on port 8000.
            </span>
          </div>
        )}

        <div className="mb-8 grid grid-cols-2 gap-4 md:grid-cols-4">
          <StatCard
            label="Total Repos"
            value={stats.total}
            icon={<FolderGit2 className="h-4 w-4 text-indigo-400" />}
          />
          <StatCard
            label="Cloned / Synced"
            value={stats.synced}
            icon={<CheckCircle2 className="h-4 w-4 text-emerald-400" />}
          />
          <StatCard
          label="Ahead / Behind"
          value={stats.outOfSync}
          icon={<Cloud className="h-4 w-4 text-sky-400" />}
          />
          <StatCard
            label="Dirty Worktrees"
            value={stats.dirty}
            icon={<AlertTriangle className="h-4 w-4 text-amber-400" />}
          />
        </div>

        <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div className="inline-flex rounded-lg border border-slate-800 bg-slate-900 p-1">
            <button
              onClick={() => setTab("repos")}
              className={`rounded-md px-4 py-1.5 text-sm font-medium transition ${
                tab === "repos"
                  ? "bg-slate-800 text-white"
                  : "text-slate-400 hover:text-slate-200"
              }`}
            >
              Repositories ({repos.length})
            </button>
            <button
              onClick={() => setTab("runs")}
              className={`rounded-md px-4 py-1.5 text-sm font-medium transition ${
                tab === "runs"
                  ? "bg-slate-800 text-white"
                  : "text-slate-400 hover:text-slate-200"
              }`}
            >
              Job Runs ({runs.length})
            </button>
          </div>

          {tab === "repos" && (
            <div className="relative w-full sm:w-72">
              <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Filter repositories..."
                className="w-full rounded-lg border border-slate-800 bg-slate-900 py-2 pl-9 pr-3 text-sm text-slate-100 placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
              />
            </div>
          )}
        </div>

        {tab === "repos" ? (
          <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-900/50">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-slate-800 text-xs uppercase tracking-wider text-slate-400">
                <tr>
                  <th className="px-5 py-3.5">Repository</th>
                  <th className="px-5 py-3.5">State</th>
                  <th className="px-5 py-3.5">Branch</th>
                  <th className="px-5 py-3.5">Ahead / Behind</th>
                  <th className="px-5 py-3.5">Dirty Files</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70">
                {filteredRepos.length === 0 ? (
                  <tr>
                    <td
                      colSpan={5}
                      className="px-5 py-10 text-center text-slate-500"
                    >
                      {loading ? "Loading repositories..." : "No repositories found."}
                    </td>
                  </tr>
                ) : (
                  filteredRepos.map((repo) => {
  const isClean =
    repo.ahead_count === 0 &&
    repo.behind_count === 0 &&
    repo.uncommitted_files === 0;
  return (
    <tr key={repo.id} className="transition hover:bg-slate-800/40">
      <td className="px-5 py-4 font-medium text-white">
        {repo.github_url ? (
          <a
            href={repo.github_url}
            target="_blank"
            rel="noreferrer"
            className="hover:text-indigo-400 hover:underline"
          >
            {repo.name}
          </a>
        ) : (
          repo.name
        )}
      </td>
      <td className="px-5 py-4">
        {isClean ? (
          <span className="inline-flex items-center rounded-full bg-emerald-500/15 px-2.5 py-0.5 text-xs font-medium text-emerald-400">
            clean
          </span>
        ) : repo.uncommitted_files > 0 ? (
          <span className="inline-flex items-center rounded-full bg-amber-500/15 px-2.5 py-0.5 text-xs font-medium text-amber-400">
            dirty
          </span>
        ) : (
          <span className="inline-flex items-center rounded-full bg-sky-500/15 px-2.5 py-0.5 text-xs font-medium text-sky-400">
            out of sync
          </span>
        )}
      </td>
      <td className="px-5 py-4 text-slate-300">
        {repo.branch ? (
          <span className="inline-flex items-center gap-1.5 font-mono text-xs">
            <GitBranch className="h-3.5 w-3.5 text-slate-500" />
            {repo.branch}
          </span>
        ) : (
          <span className="text-slate-600">—</span>
        )}
      </td>
      <td className="px-5 py-4 font-mono text-xs text-slate-300">
        {`↑${repo.ahead_count} / ↓${repo.behind_count}`}
      </td>
      <td className="px-5 py-4">
        {repo.uncommitted_files > 0 ? (
          <span
            title={repo.dirty_files.join("\n")}
            className="cursor-help rounded bg-amber-500/15 px-2 py-0.5 font-mono text-xs text-amber-400"
          >
            {repo.uncommitted_files} modified
          </span>
        ) : (
          <span className="text-xs text-slate-500">clean</span>
        )}
      </td>
    </tr>
  );
})
                )}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="grid gap-4 lg:grid-cols-2">
            <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-900/50">
              <table className="w-full text-left text-sm">
                <thead className="border-b border-slate-800 text-xs uppercase tracking-wider text-slate-400">
                  <tr>
                    <th className="px-4 py-3">Repo</th>
                    <th className="px-4 py-3">Commit</th>
                    <th className="px-4 py-3">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/70">
                  {runs.length === 0 ? (
                    <tr>
                      <td
                        colSpan={3}
                        className="px-4 py-10 text-center text-slate-500"
                      >
                        No webhook job runs yet. Trigger a push to /webhooks/github.
                      </td>
                    </tr>
                  ) : (
                    runs.map((run) => (
                      <tr
                        key={run.id}
                        onClick={() => setSelectedRun(run)}
                        className={`cursor-pointer transition hover:bg-slate-800/60 ${
                          selectedRun?.id === run.id ? "bg-slate-800/80" : ""
                        }`}
                      >
                        <td className="px-4 py-3 font-medium text-white">
                          {run.repo_name}
                        </td>
                        <td className="px-4 py-3 font-mono text-xs text-slate-400">
                          {run.branch}@{run.commit_sha}
                        </td>
                        <td className="px-4 py-3">{statusBadge(run.status)}</td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>

            <div className="flex flex-col rounded-xl border border-slate-800 bg-slate-950 p-4">
              <div className="mb-3 flex items-center gap-2 text-xs font-medium uppercase tracking-wider text-slate-400">
                <Terminal className="h-4 w-4 text-indigo-400" />
                {selectedRun
                  ? `Logs — ${selectedRun.repo_name} (${selectedRun.commit_sha})`
                  : "Select a job run to inspect logs"}
              </div>
              <pre className="max-h-96 flex-1 overflow-auto rounded-lg bg-slate-900 p-3 font-mono text-xs leading-relaxed text-slate-300">
                {selectedRun
                  ? selectedRun.logs || "(No logs captured)"
                  : "Waiting for selection..."}
              </pre>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

function StatCard({
  label,
  value,
  icon,
}: {
  label: string;
  value: number;
  icon: React.ReactNode;
}) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-4">
      <div className="flex items-center justify-between text-xs text-slate-400">
        <span>{label}</span>
        {icon}
      </div>
      <div className="mt-2 text-2xl font-semibold text-white">{value}</div>
    </div>
  );
}
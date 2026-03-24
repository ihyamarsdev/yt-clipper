"use client";

import { useCallback, useEffect, useState } from "react";

import {
  ClipJobResponse,
  listClipJobs as defaultListClipJobs,
  getClipDownloadUrl,
  deleteClipJob as defaultDeleteClipJob,
} from "../services/clipJobs";

const statusConfig: Record<
  ClipJobResponse["status"],
  { label: string; className: string }
> = {
  queued: { label: "Queued", className: "badge-queued" },
  validating: { label: "Validating", className: "badge-active" },
  downloading: { label: "Downloading", className: "badge-active" },
  clipping: { label: "Clipping", className: "badge-active" },
  ready: { label: "Ready", className: "badge-ready" },
  failed: { label: "Failed", className: "badge-failed" },
  expired: { label: "Expired", className: "badge-expired" },
};

function formatSeconds(totalSeconds: number): string {
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = totalSeconds % 60;
  return `${minutes}:${String(seconds).padStart(2, "0")}`;
}

function formatDate(value: string): string {
  return new Date(value).toLocaleString();
}

function truncateUrl(url: string, maxLen = 40): string {
  if (url.length <= maxLen) return url;
  return url.substring(0, maxLen) + "…";
}

type ClipJobManagerProps = {
  listClipJobs?: typeof defaultListClipJobs;
  deleteClipJob?: typeof defaultDeleteClipJob;
};

export function ClipJobManager({
  listClipJobs = defaultListClipJobs,
  deleteClipJob = defaultDeleteClipJob,
}: ClipJobManagerProps) {
  const [jobs, setJobs] = useState<ClipJobResponse[]>([]);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  const loadJobs = useCallback(async () => {
    setIsLoading(true);
    setError("");
    try {
      const items = await listClipJobs();
      setJobs(items);
    } catch (loadError) {
      setError(
        loadError instanceof Error
          ? loadError.message
          : "Could not load clip jobs."
      );
    } finally {
      setIsLoading(false);
    }
  }, [listClipJobs]);

  useEffect(() => {
    void loadJobs();
  }, [loadJobs]);

  async function handleDelete(jobId: string) {
    try {
      await deleteClipJob(jobId);
      await loadJobs();
    } catch (deleteError) {
      setError(
        deleteError instanceof Error
          ? deleteError.message
          : "Could not delete clip job."
      );
    }
  }

  return (
    <section className="surface-panel manager-panel">
      <div className="manager-header">
        <div>
          <p className="eyebrow font-display">Clip history</p>
          <h2 className="manager-title font-display">Generated Clips</h2>
          <p className="manager-description">
            Track and manage all your generated video clips. Download ready
            clips or check the status of pending ones.
          </p>
        </div>
        <button
          className="action-secondary"
          type="button"
          onClick={() => void loadJobs()}
        >
          Refresh
        </button>
      </div>

      {isLoading ? (
        <div className="status-panel status-neutral">Loading clip jobs…</div>
      ) : null}
      {error ? (
        <div className="status-panel status-danger">{error}</div>
      ) : null}

      {!isLoading && !error && jobs.length === 0 ? (
        <div className="status-panel status-neutral">
          No clip jobs found yet. Generate your first clip from the home page!
        </div>
      ) : null}

      <div className="clip-grid">
        {jobs.map((job) => {
          const badge = statusConfig[job.status];
          const downloadUrl =
            job.status === "ready"
              ? job.downloadUrl ?? getClipDownloadUrl(job.jobId)
              : null;

          return (
            <article className="clip-card" key={job.jobId}>
              <div className="clip-card-header">
                <span className={`status-badge ${badge.className}`}>
                  {badge.label}
                </span>
                <span className="clip-card-duration">
                  {formatSeconds(job.durationSeconds)}
                </span>
              </div>

              <div className="clip-card-body">
                <p className="clip-card-url" title={job.sourceUrl}>
                  {truncateUrl(job.sourceUrl)}
                </p>
                <p className="clip-card-range">
                  Range: {formatSeconds(job.startTimeSeconds)} →{" "}
                  {formatSeconds(job.endTimeSeconds)}
                </p>
                <p className="clip-card-meta">
                  Submitted {formatDate(job.submittedAt)}
                </p>
                {job.sourceCacheStatus ? (
                  <span className="cache-chip">
                    {job.sourceCacheStatus === "hit"
                      ? "Cache hit"
                      : "Fresh download"}
                  </span>
                ) : null}
              </div>

              {job.failureMessage ? (
                <div className="clip-card-error">
                  <p className="status-label status-label-danger">Error</p>
                  <p className="status-text">{job.failureMessage}</p>
                </div>
              ) : null}

              <div className="clip-card-actions">
                {downloadUrl ? (
                  <a className="action-primary" href={downloadUrl}>
                    Download
                  </a>
                ) : null}
                <a
                  className="action-secondary"
                  href={job.sourceUrl}
                  target="_blank"
                  rel="noreferrer"
                >
                  Source
                </a>
                <button
                  className="action-secondary"
                  type="button"
                  onClick={() => void handleDelete(job.jobId)}
                >
                  Delete
                </button>
              </div>
            </article>
          );
        })}
      </div>
    </section>
  );
}

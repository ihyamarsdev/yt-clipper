"use client";

import { FormEvent, useCallback, useEffect, useMemo, useRef, useState } from "react";

import {
  ClipJobResponse,
  ClipJobStatus,
  createClipJob as defaultCreateClipJob,
  getClipDownloadUrl,
  getClipJobStatus as defaultPollClipJobStatus,
} from "../services/clipJobs";
import {
  beginClipJobRequest,
  completeClipJobRequest,
  createInitialClipJobState,
  failClipJobRequest,
  resetClipJobState,
} from "../lib/clipJobState";
import { validateClipRequest } from "../lib/clipRequestValidation";

const POLL_INTERVAL_MS = 2000;

const pipelineStages: { key: ClipJobStatus; label: string; icon: string }[] = [
  { key: "queued", label: "Queued", icon: "⏳" },
  { key: "validating", label: "Validating", icon: "🔍" },
  { key: "downloading", label: "Downloading", icon: "⬇️" },
  { key: "clipping", label: "Clipping", icon: "✂️" },
  { key: "ready", label: "Ready", icon: "✅" },
];

function stageIndex(status: ClipJobStatus): number {
  const idx = pipelineStages.findIndex((s) => s.key === status);
  return idx === -1 ? -1 : idx;
}

function formatSeconds(totalSeconds: number): string {
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = totalSeconds % 60;
  return `${minutes}:${String(seconds).padStart(2, "0")}`;
}

type ClipRequestFormProps = {
  createClipJob?: typeof defaultCreateClipJob;
  pollClipJobStatus?: typeof defaultPollClipJobStatus;
  initialError?: string;
};

export function ClipRequestForm({
  createClipJob = defaultCreateClipJob,
  pollClipJobStatus = defaultPollClipJobStatus,
  initialError = "",
}: ClipRequestFormProps) {
  const [sourceUrl, setSourceUrl] = useState("");
  const [startTimeSeconds, setStartTimeSeconds] = useState("0");
  const [endTimeSeconds, setEndTimeSeconds] = useState("30");
  const [viewState, setViewState] = useState(createInitialClipJobState(initialError));
  const pollingRef = useRef<ReturnType<typeof setInterval> | null>(null);

  const stopPolling = useCallback(() => {
    if (pollingRef.current) {
      clearInterval(pollingRef.current);
      pollingRef.current = null;
    }
  }, []);

  const startPolling = useCallback(
    (jobId: string) => {
      stopPolling();
      pollingRef.current = setInterval(async () => {
        try {
          const latest = await pollClipJobStatus(jobId);
          setViewState(completeClipJobRequest(latest));
          if (latest.status === "ready" || latest.status === "failed" || latest.status === "expired") {
            stopPolling();
          }
        } catch {
          // keep polling on transient errors
        }
      }, POLL_INTERVAL_MS);
    },
    [pollClipJobStatus, stopPolling],
  );

  useEffect(() => {
    return () => stopPolling();
  }, [stopPolling]);

  const downloadUrl = useMemo(() => {
    if (!viewState.job || viewState.job.status !== "ready") return null;
    return viewState.job.downloadUrl ?? getClipDownloadUrl(viewState.job.jobId);
  }, [viewState.job]);

  const cacheStatusLabel =
    viewState.job?.sourceCacheStatus === "hit"
      ? "Reused cached source video"
      : viewState.job?.sourceCacheStatus === "miss"
        ? "Downloaded a fresh source video"
        : null;

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const validationMessage = validateClipRequest(
      sourceUrl,
      Number(startTimeSeconds),
      Number(endTimeSeconds),
    );

    if (validationMessage) {
      setViewState(failClipJobRequest(validationMessage));
      return;
    }

    setViewState(beginClipJobRequest());

    try {
      const createdJob = await createClipJob({
        sourceUrl,
        startTimeSeconds: Number(startTimeSeconds),
        endTimeSeconds: Number(endTimeSeconds),
      });

      setViewState(completeClipJobRequest(createdJob));

      if (createdJob.status !== "ready" && createdJob.status !== "failed" && createdJob.status !== "expired") {
        startPolling(createdJob.jobId);
      }
    } catch (submissionError) {
      setViewState(
        failClipJobRequest(
          submissionError instanceof Error
            ? submissionError.message
            : "An unexpected error occurred while generating the clip.",
        ),
      );
    }
  }

  function handleReset() {
    stopPolling();
    setViewState(resetClipJobState());
  }

  const isProcessing =
    viewState.job != null &&
    !viewState.error &&
    viewState.job.status !== "ready" &&
    viewState.job.status !== "failed" &&
    viewState.job.status !== "expired";

  const currentIndex = viewState.job ? stageIndex(viewState.job.status) : -1;

  return (
    <form className="clip-form" onSubmit={handleSubmit}>
      <div className="form-intro">
        <p className="eyebrow font-display">Clip request</p>
        <div className="form-copy">
          <h2 className="form-title font-display">Build a precise clip window</h2>
          <p className="form-description">
            Set a direct source URL, define the clip range in seconds, and let the frontend track the job
            until a download is available.
          </p>
        </div>
      </div>

      <div className="field-grid">
        <label className="field-shell field-full" htmlFor="source-url">
          <span className="field-label">YouTube URL</span>
          <input
            className="input-surface"
            id="source-url"
            placeholder="https://www.youtube.com/watch?v=..."
            value={sourceUrl}
            onChange={(event) => setSourceUrl(event.target.value)}
          />
          <span className="field-hint">Use a direct `youtube.com/watch` or `youtu.be` link.</span>
        </label>

        <label className="field-shell" htmlFor="start-time-seconds">
          <span className="field-label">Start Time (seconds)</span>
          <input
            className="input-surface"
            id="start-time-seconds"
            inputMode="numeric"
            min="0"
            step="1"
            type="number"
            value={startTimeSeconds}
            onChange={(event) => setStartTimeSeconds(event.target.value)}
          />
          <span className="field-hint">Start at zero or any later second in the source video.</span>
        </label>

        <label className="field-shell" htmlFor="end-time-seconds">
          <span className="field-label">End Time (seconds)</span>
          <input
            className="input-surface"
            id="end-time-seconds"
            inputMode="numeric"
            min="1"
            step="1"
            type="number"
            value={endTimeSeconds}
            onChange={(event) => setEndTimeSeconds(event.target.value)}
          />
          <span className="field-hint">Clips must be 5 minutes or less.</span>
        </label>
      </div>

      <div className="inline-note">
        Keep the selected range under 300 seconds to match the backend validation rules.
      </div>

      <div className="action-row">
        <button className="action-primary" disabled={viewState.isLoading || isProcessing} type="submit">
          {viewState.isLoading ? "Submitting..." : isProcessing ? "Processing..." : "Generate Clip"}
        </button>
        <button className="action-secondary" type="button" onClick={handleReset}>
          Reset
        </button>
      </div>

      <div className="status-stack" aria-live="polite">
        {viewState.isLoading ? (
          <div className="status-panel status-neutral" role="status">
            <p className="status-label">Submitting</p>
            <p className="status-text">Sending clip request to server...</p>
          </div>
        ) : null}

        {viewState.error ? (
          <div className="status-panel status-danger" role="status">
            <p className="status-label status-label-danger">Problem</p>
            <p className="status-text">{viewState.error}</p>
          </div>
        ) : null}

        {viewState.job && !viewState.error ? (
          <div className={`status-panel ${downloadUrl ? "status-success" : "status-neutral"}`} role="status">
            <div className="progress-pipeline">
              {pipelineStages.map((stage, idx) => {
                let stepClass = "pipeline-step";
                if (idx < currentIndex) stepClass += " step-done";
                else if (idx === currentIndex) stepClass += " step-active";

                return (
                  <div className={stepClass} key={stage.key}>
                    <div className="pipeline-icon">{stage.icon}</div>
                    <span className="pipeline-label">{stage.label}</span>
                    {idx < pipelineStages.length - 1 ? (
                      <div className={`pipeline-connector ${idx < currentIndex ? "connector-done" : ""}`} />
                    ) : null}
                  </div>
                );
              })}
            </div>

            <div className="job-summary">
              <div>
                <p className="status-text">
                  Range {formatSeconds(viewState.job.startTimeSeconds)} to {formatSeconds(viewState.job.endTimeSeconds)}
                  {viewState.job.durationSeconds ? ` (${formatSeconds(viewState.job.durationSeconds)} total)` : ""}
                </p>
                {cacheStatusLabel ? <p className="cache-chip">{cacheStatusLabel}</p> : null}
                {viewState.job.sourceVideoId ? (
                  <p className="status-text">Source video ID: {viewState.job.sourceVideoId}</p>
                ) : null}
              </div>

              {downloadUrl ? (
                <a className="action-primary" href={downloadUrl}>
                  Download Clip
                </a>
              ) : null}
            </div>
          </div>
        ) : null}
      </div>
    </form>
  );
}

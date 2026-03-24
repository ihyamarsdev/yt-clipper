"use client";

import { FormEvent, useCallback, useEffect, useMemo, useState } from "react";

import {
  AiStatusResponse,
  AnalyzeVideoResponse,
  ClipJobResponse,
  ClipJobStatus,
  HighlightRecommendation,
  analyzeVideo as defaultAnalyzeVideo,
  createClipJob as defaultCreateClipJob,
  getAiStatus as defaultGetAiStatus,
  getClipDownloadUrl,
  getClipJobStatus as defaultGetClipJobStatus,
  listSourceVideos as defaultListSourceVideos,
  SourceVideoRecord,
} from "../services/clipJobs";
import { validateYouTubeSourceUrl } from "../lib/clipRequestValidation";

const POLL_INTERVAL_MS = 2000;
const MAX_CLIP_COUNT = 5;

const clipStatusConfig: Record<GeneratedClipStatus, { label: string; className: string }> = {
  pending: { label: "Pending", className: "badge-queued" },
  creating: { label: "Creating", className: "badge-active" },
  queued: { label: "Queued", className: "badge-queued" },
  validating: { label: "Validating", className: "badge-active" },
  downloading: { label: "Downloading", className: "badge-active" },
  clipping: { label: "Clipping", className: "badge-active" },
  ready: { label: "Ready", className: "badge-ready" },
  failed: { label: "Failed", className: "badge-failed" },
  expired: { label: "Expired", className: "badge-expired" },
};

type SourceMode = "url" | "cached";
type GeneratedClipStatus = "pending" | "creating" | ClipJobStatus;

type GeneratedClipState = {
  key: string;
  highlight: HighlightRecommendation;
  status: GeneratedClipStatus;
  job: ClipJobResponse | null;
  error: string;
};

type SubmittedSource = {
  mode: SourceMode;
  sourceUrl: string;
  sourceLabel: string;
  sourceVideoId?: string;
};

function formatSeconds(totalSeconds: number): string {
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = totalSeconds % 60;
  return `${minutes}:${String(seconds).padStart(2, "0")}`;
}

function isTerminalStatus(status: GeneratedClipStatus): boolean {
  return status === "ready" || status === "failed" || status === "expired";
}

function getClipStatusMessage(clip: GeneratedClipState): string {
  if (clip.error) {
    return clip.error;
  }

  switch (clip.status) {
    case "pending":
      return "Waiting to create the clip job.";
    case "creating":
      return "Creating the clip job from the AI recommendation.";
    case "queued":
      return "Queued and waiting for processing.";
    case "validating":
      return "Validating the requested clip window.";
    case "downloading":
      return "Preparing the source video for clipping.";
    case "clipping":
      return "Rendering the MP4 clip now.";
    case "ready":
      return "Clip is ready to download.";
    case "failed":
      return clip.job?.failureMessage ?? "Clip generation failed.";
    case "expired":
      return "Clip expired before download.";
    default:
      return "Tracking clip progress.";
  }
}

type AutoClipAnalyzerProps = {
  getAiStatus?: typeof defaultGetAiStatus;
  analyzeVideo?: typeof defaultAnalyzeVideo;
  createClipJob?: typeof defaultCreateClipJob;
  getClipJobStatus?: typeof defaultGetClipJobStatus;
  listSourceVideos?: typeof defaultListSourceVideos;
};

export function AutoClipAnalyzer({
  getAiStatus = defaultGetAiStatus,
  analyzeVideo = defaultAnalyzeVideo,
  createClipJob = defaultCreateClipJob,
  getClipJobStatus = defaultGetClipJobStatus,
  listSourceVideos = defaultListSourceVideos,
}: AutoClipAnalyzerProps) {
  const [sourceMode, setSourceMode] = useState<SourceMode>("url");
  const [sourceUrl, setSourceUrl] = useState("");
  const [clipCount, setClipCount] = useState("3");
  const [aiStatus, setAiStatus] = useState<AiStatusResponse | null>(null);
  const [isLoadingStatus, setIsLoadingStatus] = useState(true);
  const [sourceVideos, setSourceVideos] = useState<SourceVideoRecord[]>([]);
  const [selectedSourceVideoId, setSelectedSourceVideoId] = useState("");
  const [isLoadingSourceVideos, setIsLoadingSourceVideos] = useState(true);
  const [sourceVideoError, setSourceVideoError] = useState("");
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [isCreatingClips, setIsCreatingClips] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<AnalyzeVideoResponse | null>(null);
  const [generatedClips, setGeneratedClips] = useState<GeneratedClipState[]>([]);
  const [submittedSource, setSubmittedSource] = useState<SubmittedSource | null>(null);

  function handleConnectOAuth() {
    if (!aiStatus?.oauthSupported) {
      return;
    }

    const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";
    window.open(`${apiBaseUrl}${aiStatus.oauthLoginUrl}`, "_blank", "noopener,noreferrer");
  }

  const loadSourceVideos = useCallback(async () => {
    setIsLoadingSourceVideos(true);
    setSourceVideoError("");

    try {
      const items = await listSourceVideos();
      setSourceVideos(items);
      setSelectedSourceVideoId((currentSelection) => {
        if (items.length === 0) {
          return "";
        }

        return items.some((item) => item.videoId === currentSelection)
          ? currentSelection
          : items[0].videoId;
      });
    } catch (loadError) {
      setSourceVideoError(
        loadError instanceof Error ? loadError.message : "Could not load cached source videos.",
      );
    } finally {
      setIsLoadingSourceVideos(false);
    }
  }, [listSourceVideos]);

  useEffect(() => {
    let isMounted = true;

    async function loadAiStatus() {
      try {
        const status = await getAiStatus();
        if (isMounted) {
          setAiStatus(status);
        }
      } catch (_err) {
        if (isMounted) {
          setAiStatus({
            enabled: false,
            provider: "openai",
            authMode: "disabled",
            model: "",
            oauthSupported: false,
            oauthLoginUrl: "",
            message: "Could not verify AI status from the server.",
          });
        }
      } finally {
        if (isMounted) {
          setIsLoadingStatus(false);
        }
      }
    }

    void loadAiStatus();
    void loadSourceVideos();
    window.addEventListener("focus", loadAiStatus);

    return () => {
      isMounted = false;
      window.removeEventListener("focus", loadAiStatus);
    };
  }, [getAiStatus, loadSourceVideos]);

  const isAiUnavailable = aiStatus !== null && !aiStatus.enabled;
  const selectedSourceVideo = useMemo(
    () => sourceVideos.find((video) => video.videoId === selectedSourceVideoId) ?? null,
    [selectedSourceVideoId, sourceVideos],
  );
  const requestedClipCount = Number(clipCount);
  const hasInFlightClips = generatedClips.some((clip) => !isTerminalStatus(clip.status));
  const readyClipCount = generatedClips.filter((clip) => clip.status === "ready").length;
  const failedClipCount = generatedClips.filter(
    (clip) => clip.status === "failed" || clip.status === "expired",
  ).length;

  useEffect(() => {
    const activeJobs = generatedClips
      .filter((clip) => clip.job && !isTerminalStatus(clip.status))
      .map((clip) => clip.job as ClipJobResponse);

    if (activeJobs.length === 0) {
      return;
    }

    const intervalId = window.setInterval(() => {
      void Promise.all(
        activeJobs.map(async (job) => {
          try {
            return await getClipJobStatus(job.jobId);
          } catch {
            return null;
          }
        }),
      ).then((updates) => {
        setGeneratedClips((currentClips) =>
          currentClips.map((clip) => {
            if (!clip.job) {
              return clip;
            }

            const latestJob = updates.find((job) => job?.jobId === clip.job?.jobId);
            if (!latestJob) {
              return clip;
            }

            return {
              ...clip,
              job: latestJob,
              status: latestJob.status,
              error: latestJob.failureMessage ?? "",
            };
          }),
        );
      });
    }, POLL_INTERVAL_MS);

    return () => {
      window.clearInterval(intervalId);
    };
  }, [generatedClips, getClipJobStatus]);

  function resetGenerator() {
    setError("");
    setResult(null);
    setGeneratedClips([]);
    setSubmittedSource(null);
  }

  async function handleAnalyze(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (isAiUnavailable && aiStatus) {
      setError(aiStatus.message);
      return;
    }

    if (!Number.isInteger(requestedClipCount) || requestedClipCount < 1 || requestedClipCount > MAX_CLIP_COUNT) {
      setError(`Choose between 1 and ${MAX_CLIP_COUNT} clips.`);
      return;
    }

    const nextSubmittedSource: SubmittedSource | null =
      sourceMode === "url"
        ? {
            mode: "url",
            sourceUrl: sourceUrl.trim(),
            sourceLabel: sourceUrl.trim(),
          }
        : selectedSourceVideo
          ? {
              mode: "cached",
              sourceUrl: selectedSourceVideo.canonicalUrl,
              sourceLabel: selectedSourceVideo.title,
              sourceVideoId: selectedSourceVideo.videoId,
            }
          : null;

    if (!nextSubmittedSource) {
      setError("Choose a cached source video before generating clips.");
      return;
    }

    if (sourceMode === "url") {
      const validationMessage = validateYouTubeSourceUrl(nextSubmittedSource.sourceUrl);
      if (validationMessage) {
        setError(validationMessage);
        return;
      }
    }

    setIsAnalyzing(true);
    setIsCreatingClips(false);
    setError("");
    setResult(null);
    setGeneratedClips([]);
    setSubmittedSource(nextSubmittedSource);

    try {
      const data = await analyzeVideo({
        sourceUrl: nextSubmittedSource.sourceUrl,
        clipCount: requestedClipCount,
      });
      const highlights = data.highlights.slice(0, requestedClipCount);
      const nextResult = { ...data, highlights };

      setResult(nextResult);

      if (highlights.length === 0) {
        return;
      }

      setGeneratedClips(
        highlights.map((highlight, index) => ({
          key: `${index}-${highlight.startSeconds}-${highlight.endSeconds}-${highlight.title}`,
          highlight,
          status: "pending",
          job: null,
          error: "",
        })),
      );
      setIsCreatingClips(true);

      for (const [index, highlight] of highlights.entries()) {
        setGeneratedClips((currentClips) =>
          currentClips.map((clip, clipIndex) =>
            clipIndex === index
              ? {
                  ...clip,
                  status: "creating",
                }
              : clip,
          ),
        );

        try {
          const createdJob = await createClipJob({
            sourceUrl: nextSubmittedSource.sourceUrl,
            sourceVideoId: nextSubmittedSource.sourceVideoId,
            startTimeSeconds: highlight.startSeconds,
            endTimeSeconds: highlight.endSeconds,
          });

          setGeneratedClips((currentClips) =>
            currentClips.map((clip, clipIndex) =>
              clipIndex === index
                ? {
                    ...clip,
                    job: createdJob,
                    status: createdJob.status,
                    error: createdJob.failureMessage ?? "",
                  }
                : clip,
            ),
          );
        } catch (clipError) {
          setGeneratedClips((currentClips) =>
            currentClips.map((clip, clipIndex) =>
              clipIndex === index
                ? {
                    ...clip,
                    status: "failed",
                    error: clipError instanceof Error ? clipError.message : "Failed to create the clip job.",
                  }
                : clip,
            ),
          );
        }
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Analysis failed.");
    } finally {
      setIsAnalyzing(false);
      setIsCreatingClips(false);
    }
  }

  return (
    <div className="clip-form">
      <div className="form-intro">
        <p className="eyebrow font-display">Analysis Configuration</p>
        <div className="form-copy">
          <h2 className="form-title font-display">Configure Job Parameters</h2>
          <p className="form-description">
            Provide a YouTube source URL or select from your local cache. Specify the desired number of highlights to initiate automated extraction.
          </p>
        </div>
      </div>

      {isLoadingStatus ? (
        <div className="status-panel status-neutral">
          <p className="status-label">Checking AI status</p>
          <p className="status-text">Verifying whether the server has AI credentials configured.</p>
        </div>
      ) : aiStatus ? (
        <div className={`status-panel ${aiStatus.enabled ? "status-neutral" : "status-danger"}`}>
          <p className={`status-label ${aiStatus.enabled ? "" : "status-label-danger"}`}>
            {aiStatus.enabled ? "AI Ready" : "AI Unavailable"}
          </p>
          <p className="status-text">{aiStatus.message}</p>
          {aiStatus.enabled ? (
            <p className="status-text">
              Auth mode: {aiStatus.authMode === "chatgpt_oauth" ? "ChatGPT OAuth" : "OpenAI API key"}
              {aiStatus.model ? ` - Model: ${aiStatus.model}` : ""}
            </p>
          ) : aiStatus.oauthSupported ? (
            <div className="action-row">
              <button className="action-secondary" onClick={handleConnectOAuth} type="button">
                Connect ChatGPT OAuth
              </button>
            </div>
          ) : null}
        </div>
      ) : null}

      <form className="auto-clip-form" onSubmit={handleAnalyze}>
        <div className="field-grid">
          <div className="field-shell field-full">
            <span className="field-label">Source selection</span>
            <div className="source-toggle" role="tablist" aria-label="Clip source type">
              <button
                aria-pressed={sourceMode === "url"}
                className={`source-toggle-button ${sourceMode === "url" ? "source-toggle-button-active" : ""}`}
                type="button"
                onClick={() => setSourceMode("url")}
              >
                Use URL
              </button>
              <button
                aria-pressed={sourceMode === "cached"}
                className={`source-toggle-button ${sourceMode === "cached" ? "source-toggle-button-active" : ""}`}
                type="button"
                onClick={() => setSourceMode("cached")}
              >
                Use cached video
              </button>
            </div>
            <span className="field-hint">Switch between a fresh YouTube link and a source that is already cached.</span>
          </div>

          {sourceMode === "url" ? (
            <label className="field-shell field-full" htmlFor="auto-clip-url">
              <span className="field-label">YouTube URL</span>
              <input
                className="input-surface"
                id="auto-clip-url"
                placeholder="https://www.youtube.com/watch?v=..."
                value={sourceUrl}
                onChange={(event) => setSourceUrl(event.target.value)}
              />
              <span className="field-hint">Use a direct `youtube.com/watch` or `youtu.be` link.</span>
            </label>
          ) : (
            <div className="field-shell field-full">
              <div className="source-picker-header">
                <div className="source-picker-copy">
                  <span className="field-label">Cached source videos</span>
                  <span className="field-hint">Choose a cached video to skip re-pasting the original URL.</span>
                </div>
                <button className="action-secondary" type="button" onClick={() => void loadSourceVideos()}>
                  Refresh cache
                </button>
              </div>

              {isLoadingSourceVideos ? (
                <div className="status-panel status-neutral">
                  <p className="status-label">Loading cache</p>
                  <p className="status-text">Fetching reusable source videos for the generator.</p>
                </div>
              ) : null}

              {sourceVideoError ? (
                <div className="status-panel status-danger">
                  <p className="status-label status-label-danger">Cache unavailable</p>
                  <p className="status-text">{sourceVideoError}</p>
                </div>
              ) : null}

              {!isLoadingSourceVideos && !sourceVideoError && sourceVideos.length === 0 ? (
                <div className="status-panel status-neutral">
                  <p className="status-label">No cached videos yet</p>
                  <p className="status-text">Download a clip once or visit the cache manager to populate this list.</p>
                </div>
              ) : null}

              {!isLoadingSourceVideos && sourceVideos.length > 0 ? (
                <div className="video-grid">
                  {sourceVideos.map((video) => {
                    const isSelected = video.videoId === selectedSourceVideoId;

                    return (
                      <button
                        aria-pressed={isSelected}
                        className={`video-card source-video-button ${isSelected ? "source-video-button-selected" : ""}`}
                        key={video.videoId}
                        type="button"
                        onClick={() => setSelectedSourceVideoId(video.videoId)}
                      >
                        <div className="video-card-copy">
                          <p className="status-label">{video.videoId}</p>
                          <h3 className="video-card-title">{video.title}</h3>
                          <p className="video-card-text">Duration {formatSeconds(video.durationSeconds)}</p>
                          <p className="video-card-text">Reuses {video.canonicalUrl}</p>
                        </div>
                        <span className="cache-chip">
                          {isSelected ? "Selected cached source" : "Use cached source"}
                        </span>
                      </button>
                    );
                  })}
                </div>
              ) : null}
            </div>
          )}

          <label className="field-shell" htmlFor="clip-count">
            <span className="field-label">Clip count</span>
            <input
              className="input-surface"
              id="clip-count"
              inputMode="numeric"
              max={MAX_CLIP_COUNT}
              min="1"
              step="1"
              type="number"
              value={clipCount}
              onChange={(event) => setClipCount(event.target.value)}
            />
            <span className="field-hint">Request between 1 and {MAX_CLIP_COUNT} AI-selected highlights.</span>
          </label>

          <div className="field-shell">
            <span className="field-label">What happens next</span>
            <div className="inline-note generator-inline-note">
              The generator analyzes the full video first, then creates clip jobs for the returned highlights
              and keeps each one updated below.
            </div>
          </div>
        </div>

        <div className="action-row">
          <button
            className="action-primary"
            disabled={isAnalyzing || isCreatingClips || isLoadingStatus || isAiUnavailable}
            type="submit"
          >
            {isLoadingStatus
              ? "Checking AI..."
              : isAiUnavailable
                ? "AI Needs Setup"
                : isAnalyzing
                  ? "Analyzing..."
                  : isCreatingClips
                    ? "Creating clips..."
                    : "Generate AI Clips"}
          </button>
          <button className="action-secondary" type="button" onClick={resetGenerator}>
            Reset results
          </button>
        </div>
      </form>

      {isAnalyzing ? (
        <div className="status-panel status-neutral">
          <div className="ai-loading">
            <div className="ai-loading-pulse" />
            <div>
              <p className="status-label">AI is analyzing the source...</p>
              <p className="status-text">
                {submittedSource?.mode === "cached"
                  ? "Using the selected cached source video to prepare the next set of clips."
                  : "This may take a moment depending on video length."}
              </p>
            </div>
          </div>
        </div>
      ) : null}

      {isCreatingClips ? (
        <div className="status-panel status-neutral">
          <p className="status-label">Creating clip jobs</p>
          <p className="status-text">
            Turning AI recommendations into clip jobs so each highlight can move through processing.
          </p>
        </div>
      ) : null}

      {error ? (
        <div className="status-panel status-danger">
          <p className="status-label status-label-danger">Error</p>
          <p className="status-text">{error}</p>
        </div>
      ) : null}

      {result ? (
        <div className="recommendation-results">
          <div className="recommendation-header">
            <h3 className="font-display">{result.videoTitle}</h3>
            <span className="cache-chip">{formatSeconds(result.videoDuration)} total</span>
            <span className="cache-chip">{result.highlights.length} clip{result.highlights.length === 1 ? "" : "s"}</span>
            {submittedSource?.mode === "cached" ? <span className="cache-chip">Cached source selected</span> : null}
          </div>

          {submittedSource ? (
            <p className="status-text">
              Source: {submittedSource.sourceLabel}
              {submittedSource.sourceVideoId ? ` (${submittedSource.sourceVideoId})` : ""}
            </p>
          ) : null}

          {generatedClips.length > 0 ? (
            <div className="status-panel status-neutral generated-clip-summary">
              <p className="status-label">Generation summary</p>
              <p className="status-text">
                {readyClipCount} ready, {generatedClips.length - readyClipCount - failedClipCount} processing, {failedClipCount} with issues.
              </p>
              {hasInFlightClips ? (
                <p className="status-text">Statuses refresh automatically while the jobs are running.</p>
              ) : null}
            </div>
          ) : null}

          {result.highlights.length === 0 ? (
            <div className="status-panel status-neutral">
              <p className="status-label">No highlights returned</p>
              <p className="status-text">
                The transcript may be too short or too generic for the requested clip count.
              </p>
            </div>
          ) : null}

          <div className="recommendation-grid">
            {generatedClips.map((clip, idx) => {
              const statusDetails = clipStatusConfig[clip.status];
              const downloadUrl = clip.job?.status === "ready"
                ? clip.job.downloadUrl ?? getClipDownloadUrl(clip.job.jobId)
                : null;

              return (
                <article className="recommendation-card" key={clip.key}>
                  <div className="recommendation-card-header">
                    <span className={`status-badge ${statusDetails.className}`}>{statusDetails.label}</span>
                    <span className="clip-card-duration">{formatSeconds(clip.highlight.durationSeconds)}</span>
                  </div>
                  <h4 className="recommendation-title">#{idx + 1} {clip.highlight.title}</h4>
                  <p className="clip-card-range">
                    {formatSeconds(clip.highlight.startSeconds)} to {formatSeconds(clip.highlight.endSeconds)}
                  </p>
                  <p className="recommendation-reason">{clip.highlight.reason}</p>
                  <p className="clip-card-meta">{getClipStatusMessage(clip)}</p>
                  {clip.job?.sourceCacheStatus ? (
                    <span className="cache-chip">
                      {clip.job.sourceCacheStatus === "hit" ? "Cache hit" : "Fresh download"}
                    </span>
                  ) : submittedSource?.mode === "cached" ? (
                    <span className="cache-chip">Selected cached source</span>
                  ) : null}
                  {clip.job?.sourceVideoId ? (
                    <p className="clip-card-meta">Source video ID: {clip.job.sourceVideoId}</p>
                  ) : null}
                  {clip.error ? (
                    <div className="clip-card-error">
                      <p className="status-label status-label-danger">Problem</p>
                      <p className="status-text">{clip.error}</p>
                    </div>
                  ) : null}
                  <div className="clip-card-actions">
                    {downloadUrl ? (
                      <a className="action-primary" href={downloadUrl}>
                        Download Clip
                      </a>
                    ) : (
                      <button className="action-secondary" disabled type="button">
                        {statusDetails.label}
                      </button>
                    )}
                    <a className="action-secondary" href={submittedSource?.sourceUrl ?? clip.job?.sourceUrl ?? "#"} rel="noreferrer" target="_blank">
                      Source
                    </a>
                  </div>
                </article>
              );
            })}
          </div>
        </div>
      ) : null}
    </div>
  );
}

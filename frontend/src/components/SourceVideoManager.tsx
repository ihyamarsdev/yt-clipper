"use client";

import { useCallback, useEffect, useState } from "react";

import {
  deleteSourceVideo as defaultDeleteSourceVideo,
  listSourceVideos as defaultListSourceVideos,
  SourceVideoRecord,
} from "../services/clipJobs";


type SourceVideoManagerProps = {
  listSourceVideos?: typeof defaultListSourceVideos;
  deleteSourceVideo?: typeof defaultDeleteSourceVideo;
};

function formatDuration(totalSeconds: number): string {
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = totalSeconds % 60;
  return `${minutes}:${String(seconds).padStart(2, "0")}`;
}

function formatDate(value: string): string {
  return new Date(value).toLocaleString();
}

export function SourceVideoManager({
  listSourceVideos = defaultListSourceVideos,
  deleteSourceVideo = defaultDeleteSourceVideo,
}: SourceVideoManagerProps) {
  const [videos, setVideos] = useState<SourceVideoRecord[]>([]);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  const loadVideos = useCallback(async () => {
    setIsLoading(true);
    setError("");
    try {
      const items = await listSourceVideos();
      setVideos(items);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Could not load cached videos.");
    } finally {
      setIsLoading(false);
    }
  }, [listSourceVideos]);

  useEffect(() => {
    void loadVideos();
  }, [loadVideos]);

  async function handleDelete(videoId: string) {
    try {
      await deleteSourceVideo(videoId);
      await loadVideos();
    } catch (deleteError) {
      setError(deleteError instanceof Error ? deleteError.message : "Could not delete cached video.");
    }
  }

  return (
    <section className="surface-panel manager-panel">
      <div className="manager-header">
        <div>
          <p className="eyebrow font-display">Video management</p>
          <h2 className="manager-title font-display">Cached source videos</h2>
          <p className="manager-description">
            Reuse previously downloaded source videos instead of downloading the same video for every new clip.
          </p>
        </div>
        <button className="action-secondary" type="button" onClick={() => void loadVideos()}>
          Refresh list
        </button>
      </div>

      {isLoading ? <div className="status-panel status-neutral">Loading cached videos...</div> : null}
      {error ? <div className="status-panel status-danger">{error}</div> : null}

      {!isLoading && !error && videos.length === 0 ? (
        <div className="status-panel status-neutral">No source videos are cached yet.</div>
      ) : null}

      <div className="video-grid">
        {videos.map((video) => (
          <article className="video-card" key={video.videoId}>
            <div className="video-card-copy">
              <p className="status-label">{video.videoId}</p>
              <h3 className="video-card-title">{video.title}</h3>
              <p className="video-card-text">Duration {formatDuration(video.durationSeconds)}</p>
              <p className="video-card-text">Cached {formatDate(video.cachedAt)}</p>
              <p className="video-card-text">Last reused {formatDate(video.lastAccessedAt)}</p>
            </div>
            <div className="video-card-actions">
              <a className="action-secondary" href={video.canonicalUrl} rel="noreferrer" target="_blank">
                Open source
              </a>
              <button className="action-primary" type="button" onClick={() => void handleDelete(video.videoId)}>
                Delete cache
              </button>
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}

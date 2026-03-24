import React from "react";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { AutoClipAnalyzer } from "../../src/components/AutoClipAnalyzer";


function createAiReadyStatus() {
  return {
    enabled: true,
    provider: "openai",
    authMode: "chatgpt_oauth" as const,
    model: "gpt-5.1-codex-mini",
    oauthSupported: true,
    oauthLoginUrl: "/ai/oauth/login",
    message: "AI uses server-side ChatGPT OAuth credentials.",
  };
}

function createReadyJob(jobId: string, sourceUrl: string, startTimeSeconds: number, endTimeSeconds: number) {
  return {
    jobId,
    status: "ready" as const,
    sourceUrl,
    sourceVideoId: "abc123",
    sourceCacheStatus: "hit",
    startTimeSeconds,
    endTimeSeconds,
    durationSeconds: endTimeSeconds - startTimeSeconds,
    failureCode: null,
    failureMessage: null,
    retryable: null,
    downloadUrl: `http://localhost:8000/clip-jobs/${jobId}/download`,
    expiresAt: null,
    submittedAt: "2026-03-23T00:00:00Z",
    updatedAt: "2026-03-23T00:00:05Z",
  };
}


describe("AutoClipAnalyzer AI status", () => {
  it("shows the configured ChatGPT OAuth mode returned by the server", async () => {
    render(
      <AutoClipAnalyzer
        getAiStatus={vi.fn().mockResolvedValue(createAiReadyStatus())}
        analyzeVideo={vi.fn()}
        createClipJob={vi.fn()}
        getClipJobStatus={vi.fn()}
        listSourceVideos={vi.fn().mockResolvedValue([])}
      />,
    );

    await waitFor(() => {
      expect(screen.getByText(/server-side chatgpt oauth credentials/i)).toBeInTheDocument();
    });
    expect(screen.getByText(/Auth mode: ChatGPT OAuth/i)).toBeInTheDocument();
  });

  it("disables analysis when the server has no AI credentials", async () => {
    render(
      <AutoClipAnalyzer
        getAiStatus={vi.fn().mockResolvedValue({
          enabled: false,
          provider: "openai",
          authMode: "disabled",
          model: "",
          oauthSupported: true,
          oauthLoginUrl: "/ai/oauth/login",
          message: "AI is unavailable until the server is configured.",
        })}
        analyzeVideo={vi.fn()}
        createClipJob={vi.fn()}
        getClipJobStatus={vi.fn()}
        listSourceVideos={vi.fn().mockResolvedValue([])}
      />,
    );

    await waitFor(() => {
      expect(screen.getByText(/AI is unavailable until the server is configured/i)).toBeInTheDocument();
    });
    expect(
      screen.getByRole("button", { name: /AI Needs Setup/i }),
    ).toBeDisabled();
  });

  it("passes clip count into analysis and creates one clip job per returned highlight", async () => {
    const analyzeVideo = vi.fn().mockResolvedValue({
      videoTitle: "Launch recap",
      videoDuration: 540,
      highlights: [
        {
          title: "Opening hook",
          startSeconds: 10,
          endSeconds: 42,
          durationSeconds: 32,
          reason: "Strong first beat.",
        },
        {
          title: "Feature reveal",
          startSeconds: 88,
          endSeconds: 124,
          durationSeconds: 36,
          reason: "Best product explanation.",
        },
        {
          title: "Audience reaction",
          startSeconds: 200,
          endSeconds: 228,
          durationSeconds: 28,
          reason: "High engagement moment.",
        },
      ],
    });
    const createClipJob = vi
      .fn()
      .mockResolvedValueOnce(
        createReadyJob(
          "job-1",
          "https://www.youtube.com/watch?v=demo1234567",
          10,
          42,
        ),
      )
      .mockResolvedValueOnce(
        createReadyJob(
          "job-2",
          "https://www.youtube.com/watch?v=demo1234567",
          88,
          124,
        ),
      );

    render(
      <AutoClipAnalyzer
        getAiStatus={vi.fn().mockResolvedValue(createAiReadyStatus())}
        analyzeVideo={analyzeVideo}
        createClipJob={createClipJob}
        getClipJobStatus={vi.fn()}
        listSourceVideos={vi.fn().mockResolvedValue([])}
      />,
    );

    await screen.findByRole("button", { name: /Generate AI Clips/i });

    fireEvent.change(screen.getByLabelText(/YouTube URL/i), {
      target: { value: "https://www.youtube.com/watch?v=demo1234567" },
    });
    fireEvent.change(screen.getByLabelText(/Clip count/i), {
      target: { value: "2" },
    });
    fireEvent.click(screen.getByRole("button", { name: /Generate AI Clips/i }));

    await waitFor(() => {
      expect(analyzeVideo).toHaveBeenCalledWith({
        sourceUrl: "https://www.youtube.com/watch?v=demo1234567",
        clipCount: 2,
      });
    });

    await waitFor(() => {
      expect(createClipJob).toHaveBeenCalledTimes(2);
    });

    expect(createClipJob).toHaveBeenNthCalledWith(1, {
      sourceUrl: "https://www.youtube.com/watch?v=demo1234567",
      startTimeSeconds: 10,
      endTimeSeconds: 42,
    });
    expect(createClipJob).toHaveBeenNthCalledWith(2, {
      sourceUrl: "https://www.youtube.com/watch?v=demo1234567",
      startTimeSeconds: 88,
      endTimeSeconds: 124,
    });
    expect(screen.getAllByRole("link", { name: /Download Clip/i })).toHaveLength(2);
    expect(screen.queryByText(/Audience reaction/i)).not.toBeInTheDocument();
  });

  it("supports selecting a cached source video for generation", async () => {
    const analyzeVideo = vi.fn().mockResolvedValue({
      videoTitle: "Cached highlight run",
      videoDuration: 420,
      highlights: [
        {
          title: "Best quote",
          startSeconds: 30,
          endSeconds: 58,
          durationSeconds: 28,
          reason: "Clear payoff moment.",
        },
      ],
    });
    const createClipJob = vi.fn().mockResolvedValue(
      createReadyJob(
        "job-cache-1",
        "https://www.youtube.com/watch?v=cached-video-2",
        30,
        58,
      ),
    );

    render(
      <AutoClipAnalyzer
        getAiStatus={vi.fn().mockResolvedValue(createAiReadyStatus())}
        analyzeVideo={analyzeVideo}
        createClipJob={createClipJob}
        getClipJobStatus={vi.fn()}
        listSourceVideos={vi.fn().mockResolvedValue([
          {
            videoId: "video-1",
            canonicalUrl: "https://www.youtube.com/watch?v=cached-video-1",
            title: "First Cached Video",
            sourceType: "youtube",
            durationSeconds: 180,
            storagePath: "/tmp/video-1.mp4",
            fileSizeBytes: 1024,
            cachedAt: "2026-03-22T10:00:00Z",
            lastAccessedAt: "2026-03-22T11:00:00Z",
          },
          {
            videoId: "video-2",
            canonicalUrl: "https://www.youtube.com/watch?v=cached-video-2",
            title: "Second Cached Video",
            sourceType: "youtube",
            durationSeconds: 240,
            storagePath: "/tmp/video-2.mp4",
            fileSizeBytes: 2048,
            cachedAt: "2026-03-22T12:00:00Z",
            lastAccessedAt: "2026-03-22T13:00:00Z",
          },
        ])}
      />,
    );

    await screen.findByRole("button", { name: /Generate AI Clips/i });

    fireEvent.click(screen.getByRole("button", { name: /Use cached video/i }));

    await waitFor(() => {
      expect(screen.getByRole("button", { name: /Second Cached Video/i })).toBeInTheDocument();
    });

    fireEvent.click(screen.getByRole("button", { name: /Second Cached Video/i }));
    fireEvent.click(screen.getByRole("button", { name: /Generate AI Clips/i }));

    await waitFor(() => {
      expect(analyzeVideo).toHaveBeenCalledWith({
        sourceUrl: "https://www.youtube.com/watch?v=cached-video-2",
        clipCount: 3,
      });
    });

    await waitFor(() => {
      expect(createClipJob).toHaveBeenCalledWith({
        sourceUrl: "https://www.youtube.com/watch?v=cached-video-2",
        sourceVideoId: "video-2",
        startTimeSeconds: 30,
        endTimeSeconds: 58,
      });
    });

    expect(screen.getByText(/Cached source selected/i)).toBeInTheDocument();
    expect(screen.getByText(/Source: Second Cached Video \(video-2\)/i)).toBeInTheDocument();
  });
});

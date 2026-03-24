export type CreateClipJobInput = {
  sourceUrl: string;
  sourceVideoId?: string;
  startTimeSeconds: number;
  endTimeSeconds: number;
};

export type ClipJobStatus =
  | "queued"
  | "validating"
  | "downloading"
  | "clipping"
  | "ready"
  | "failed"
  | "expired";

export type ClipJobResponse = {
  jobId: string;
  status: ClipJobStatus;
  sourceUrl: string;
  sourceVideoId?: string | null;
  sourceCacheStatus?: string | null;
  startTimeSeconds: number;
  endTimeSeconds: number;
  durationSeconds: number;
  failureCode?: string | null;
  failureMessage?: string | null;
  retryable?: boolean | null;
  downloadUrl?: string | null;
  expiresAt?: string | null;
  submittedAt: string;
  updatedAt: string;
};

export type ErrorResponse = {
  detail?: string;
  message?: string;
};

export type SourceVideoRecord = {
  videoId: string;
  canonicalUrl: string;
  title: string;
  sourceType: string;
  durationSeconds: number;
  storagePath: string;
  fileSizeBytes: number;
  cachedAt: string;
  lastAccessedAt: string;
};

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

async function parseJson<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const errorPayload = (await response.json().catch(() => ({ message: response.statusText }))) as ErrorResponse;
    throw new Error(errorPayload.detail ?? errorPayload.message ?? "Request failed");
  }

  return (await response.json()) as T;
}

export async function createClipJob(input: CreateClipJobInput): Promise<ClipJobResponse> {
  const response = await fetch(`${API_BASE_URL}/clip-jobs`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(input),
  });

  return parseJson<ClipJobResponse>(response);
}

export async function getClipJobStatus(jobId: string): Promise<ClipJobResponse> {
  const response = await fetch(`${API_BASE_URL}/clip-jobs/${jobId}`);
  return parseJson<ClipJobResponse>(response);
}

export function getClipDownloadUrl(jobId: string): string {
  return `${API_BASE_URL}/clip-jobs/${jobId}/download`;
}

export async function listClipJobs(): Promise<ClipJobResponse[]> {
  const response = await fetch(`${API_BASE_URL}/clip-jobs`, {
    cache: "no-store",
  });
  return parseJson<ClipJobResponse[]>(response);
}

export async function deleteClipJob(jobId: string): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/clip-jobs/${jobId}`, {
    method: "DELETE",
  });

  if (!response.ok) {
    const errorPayload = (await response.json().catch(() => ({ message: response.statusText }))) as ErrorResponse;
    throw new Error(errorPayload.detail ?? errorPayload.message ?? "Delete failed");
  }
}

export async function listSourceVideos(): Promise<SourceVideoRecord[]> {
  const response = await fetch(`${API_BASE_URL}/source-videos`, {
    cache: "no-store",
  });
  return parseJson<SourceVideoRecord[]>(response);
}

export async function deleteSourceVideo(videoId: string): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/source-videos/${videoId}`, {
    method: "DELETE",
  });

  if (!response.ok) {
    const errorPayload = (await response.json().catch(() => ({ message: response.statusText }))) as ErrorResponse;
    throw new Error(errorPayload.detail ?? errorPayload.message ?? "Delete failed");
  }
}

export type HighlightRecommendation = {
  title: string;
  startSeconds: number;
  endSeconds: number;
  durationSeconds: number;
  reason: string;
};

export type AnalyzeVideoResponse = {
  videoTitle: string;
  videoDuration: number;
  highlights: HighlightRecommendation[];
};

export type AnalyzeVideoInput = {
  sourceUrl: string;
  clipCount?: number;
};

export type AiStatusResponse = {
  enabled: boolean;
  provider: string;
  authMode: "disabled" | "openai_api_key" | "chatgpt_oauth";
  model: string;
  oauthSupported: boolean;
  oauthLoginUrl: string;
  message: string;
};

export async function analyzeVideo(input: AnalyzeVideoInput | string): Promise<AnalyzeVideoResponse> {
  const payload = typeof input === "string" ? { sourceUrl: input } : input;

  const response = await fetch(`${API_BASE_URL}/auto-clip/analyze`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  return parseJson<AnalyzeVideoResponse>(response);
}

export async function getAiStatus(): Promise<AiStatusResponse> {
  const response = await fetch(`${API_BASE_URL}/ai/status`);
  return parseJson<AiStatusResponse>(response);
}

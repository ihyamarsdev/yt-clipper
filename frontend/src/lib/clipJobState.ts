import { ClipJobResponse } from "../services/clipJobs";

export type ClipJobViewState = {
  isLoading: boolean;
  error: string;
  job: ClipJobResponse | null;
};

export function createInitialClipJobState(initialError = ""): ClipJobViewState {
  return {
    isLoading: false,
    error: initialError,
    job: null,
  };
}

export function beginClipJobRequest(): ClipJobViewState {
  return {
    isLoading: true,
    error: "",
    job: null,
  };
}

export function completeClipJobRequest(job: ClipJobResponse): ClipJobViewState {
  return {
    isLoading: false,
    error: job.failureMessage ?? "",
    job,
  };
}

export function failClipJobRequest(message: string): ClipJobViewState {
  return {
    isLoading: false,
    error: message,
    job: null,
  };
}

export function resetClipJobState(): ClipJobViewState {
  return createInitialClipJobState();
}

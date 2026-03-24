const MAX_CLIP_DURATION_SECONDS = 300;

function isSupportedYouTubeUrl(sourceUrl: string): boolean {
  try {
    const parsed = new URL(sourceUrl);
    const host = parsed.hostname.toLowerCase();
    if (host === "youtu.be") {
      return parsed.pathname.length > 1;
    }
    return (host === "youtube.com" || host === "www.youtube.com") && parsed.pathname === "/watch" && parsed.searchParams.has("v");
  } catch {
    return false;
  }
}

export function validateYouTubeSourceUrl(sourceUrl: string): string | null {
  if (!isSupportedYouTubeUrl(sourceUrl)) {
    return "Enter a direct YouTube video URL.";
  }

  return null;
}

export function validateClipRequest(sourceUrl: string, startTimeSeconds: number, endTimeSeconds: number): string | null {
  const sourceUrlValidationMessage = validateYouTubeSourceUrl(sourceUrl);
  if (sourceUrlValidationMessage) {
    return sourceUrlValidationMessage;
  }

  if (!Number.isFinite(startTimeSeconds) || !Number.isFinite(endTimeSeconds)) {
    return "Enter valid start and end times.";
  }

  if (startTimeSeconds < 0) {
    return "Start time must be zero or greater.";
  }

  if (endTimeSeconds <= startTimeSeconds) {
    return "End time must be greater than start time.";
  }

  if (endTimeSeconds - startTimeSeconds > MAX_CLIP_DURATION_SECONDS) {
    return "Requested clips must be 5 minutes or less.";
  }

  return null;
}

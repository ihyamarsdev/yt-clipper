from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import NoTranscriptFound


def extract_video_id(source_url: str) -> str:
    parsed = urlparse(source_url)
    if parsed.hostname == "youtu.be":
        return parsed.path.lstrip("/")

    if parsed.hostname and parsed.hostname.endswith("youtube.com"):
        query_video_id = parse_qs(parsed.query).get("v")
        if query_video_id and query_video_id[0]:
            return query_video_id[0]

        path_parts = [part for part in parsed.path.split("/") if part]
        for marker in ("embed", "shorts", "live", "v"):
            if marker in path_parts:
                marker_index = path_parts.index(marker)
                if marker_index + 1 < len(path_parts):
                    return path_parts[marker_index + 1]

    raise ValueError(f"Could not determine YouTube video ID from URL: {source_url}")


def pick_transcript(transcript_list):
    try:
        return transcript_list.find_transcript(["en", "id"])
    except NoTranscriptFound:
        pass

    manual = []
    generated = []
    for transcript in transcript_list:
        if getattr(transcript, "is_generated", False):
            generated.append(transcript)
        else:
            manual.append(transcript)

    if manual:
        return manual[0]
    if generated:
        return generated[0]
    raise RuntimeError("no transcript available")


def sanitize_text(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text)
    return text.strip()


def format_srt_time(seconds: float) -> str:
    total_ms = max(0, int(round(seconds * 1000)))
    hours = total_ms // 3_600_000
    minutes = (total_ms % 3_600_000) // 60_000
    secs = (total_ms % 60_000) // 1000
    millis = total_ms % 1000
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: fetch_subtitles.py <youtube_url> <output_path>", file=sys.stderr)
        return 2

    source_url = sys.argv[1]
    output_path = Path(sys.argv[2])
    output_path.parent.mkdir(parents=True, exist_ok=True)

    video_id = extract_video_id(source_url)
    transcript_list = YouTubeTranscriptApi().list(video_id)
    transcript = pick_transcript(transcript_list)
    snippets = transcript.fetch(preserve_formatting=False)

    lines: list[str] = []
    cue_number = 1
    for snippet in snippets:
        text = sanitize_text(snippet.text)
        if not text:
            continue
        start = float(snippet.start)
        duration = float(snippet.duration)
        end = start + duration
        lines.extend(
            [
                str(cue_number),
                f"{format_srt_time(start)} --> {format_srt_time(end)}",
                text,
                "",
            ]
        )
        cue_number += 1

    if cue_number == 1:
        print("no subtitle cues found", file=sys.stderr)
        return 1

    output_path.write_text("\n".join(lines), encoding="utf-8")
    print(str(output_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

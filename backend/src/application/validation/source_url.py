from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import parse_qs, urlparse


SUPPORTED_HOSTS = {"youtube.com", "www.youtube.com", "youtu.be"}


@dataclass(frozen=True, slots=True)
class ValidatedSourceUrl:
    canonical_url: str
    video_id: str
    source_type: str = "youtube_video"


class InvalidSourceUrlError(ValueError):
    pass


def validate_source_url(source_url: str) -> ValidatedSourceUrl:
    parsed = urlparse(source_url)
    host = parsed.netloc.lower()

    if host not in SUPPORTED_HOSTS:
        raise InvalidSourceUrlError("Unsupported video source")

    if host == "youtu.be":
        video_id = parsed.path.strip("/")
    else:
        if parsed.path != "/watch":
            raise InvalidSourceUrlError("Only direct YouTube video links are supported")
        video_id = parse_qs(parsed.query).get("v", [""])[0]

    if not video_id:
        raise InvalidSourceUrlError("Missing YouTube video identifier")

    return ValidatedSourceUrl(
        canonical_url=f"https://www.youtube.com/watch?v={video_id}",
        video_id=video_id,
    )

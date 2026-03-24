from __future__ import annotations

from dataclasses import dataclass


MAX_CLIP_DURATION_SECONDS = 300


@dataclass(frozen=True, slots=True)
class ValidatedClipRange:
    start_time_seconds: int
    end_time_seconds: int
    duration_seconds: int


class InvalidClipRangeError(ValueError):
    pass


def validate_clip_range(start_time_seconds: int, end_time_seconds: int) -> ValidatedClipRange:
    if start_time_seconds < 0:
        raise InvalidClipRangeError("Start time must be zero or greater")
    if end_time_seconds <= start_time_seconds:
        raise InvalidClipRangeError("End time must be greater than start time")

    duration_seconds = end_time_seconds - start_time_seconds
    if duration_seconds > MAX_CLIP_DURATION_SECONDS:
        raise InvalidClipRangeError("Requested clips must be 5 minutes or less")

    return ValidatedClipRange(
        start_time_seconds=start_time_seconds,
        end_time_seconds=end_time_seconds,
        duration_seconds=duration_seconds,
    )

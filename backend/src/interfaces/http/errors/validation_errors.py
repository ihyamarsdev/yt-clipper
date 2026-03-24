from __future__ import annotations

from fastapi import HTTPException, status

from application.validation.clip_range import InvalidClipRangeError
from application.validation.source_url import InvalidSourceUrlError
from domain.job_status import FailureCode


def build_validation_error(exc: Exception) -> HTTPException:
    if isinstance(exc, InvalidSourceUrlError):
        code = FailureCode.INVALID_URL.value
    elif isinstance(exc, InvalidClipRangeError):
        message = str(exc)
        code = (
            FailureCode.DURATION_EXCEEDED.value
            if "5 minutes or less" in message
            else FailureCode.INVALID_RANGE.value
        )
    else:
        code = FailureCode.UNKNOWN_FAILURE.value

    return HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail={
            "code": code,
            "message": str(exc),
            "retryable": True,
        },
    )

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

from domain.job_status import FailureCode, JobStatus


class CreateClipJobRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)
    source_url: HttpUrl = Field(alias="sourceUrl")
    source_video_id: str | None = Field(default=None, alias="sourceVideoId")
    start_time_seconds: int = Field(alias="startTimeSeconds", ge=0)
    end_time_seconds: int = Field(alias="endTimeSeconds", ge=1)
    subtitle_enabled: bool = Field(default=False, alias="subtitleEnabled")


class ClipJobResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    job_id: str = Field(alias="jobId")
    status: JobStatus
    source_url: HttpUrl = Field(alias="sourceUrl")
    source_video_id: str | None = Field(default=None, alias="sourceVideoId")
    source_cache_status: str | None = Field(default=None, alias="sourceCacheStatus")
    start_time_seconds: int = Field(alias="startTimeSeconds")
    end_time_seconds: int = Field(alias="endTimeSeconds")
    duration_seconds: int = Field(alias="durationSeconds", le=300)
    progress_percentage: int = Field(default=0, alias="progressPercentage", ge=0, le=100)
    subtitle_enabled: bool = Field(default=False, alias="subtitleEnabled")
    failure_code: FailureCode | None = Field(default=None, alias="failureCode")
    failure_message: str | None = Field(default=None, alias="failureMessage")
    retryable: bool | None = None
    download_url: HttpUrl | None = Field(default=None, alias="downloadUrl")
    expires_at: datetime | None = Field(default=None, alias="expiresAt")
    submitted_at: datetime = Field(alias="submittedAt")
    updated_at: datetime = Field(alias="updatedAt")


class ErrorResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    code: str
    message: str
    retryable: bool | None = None


class SourceVideoResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    video_id: str = Field(alias="videoId")
    canonical_url: HttpUrl = Field(alias="canonicalUrl")
    title: str
    source_type: str = Field(alias="sourceType")
    duration_seconds: int = Field(alias="durationSeconds")
    storage_path: str = Field(alias="storagePath")
    file_size_bytes: int = Field(alias="fileSizeBytes")
    cached_at: datetime = Field(alias="cachedAt")
    last_accessed_at: datetime = Field(alias="lastAccessedAt")

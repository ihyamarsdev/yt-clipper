from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

import boto3
from botocore.client import BaseClient
from botocore.exceptions import ClientError


@dataclass(frozen=True, slots=True)
class ObjectStorageSettings:
    endpoint_url: str
    access_key_id: str
    secret_access_key: str
    bucket_name: str
    region_name: str = "us-east-1"
    public_base_url: str | None = None


class ObjectStore:
    def __init__(self, settings: ObjectStorageSettings) -> None:
        self._settings = settings
        self._client: BaseClient = boto3.client(
            "s3",
            endpoint_url=settings.endpoint_url,
            aws_access_key_id=settings.access_key_id,
            aws_secret_access_key=settings.secret_access_key,
            region_name=settings.region_name,
        )

    def ensure_bucket(self) -> None:
        try:
            self._client.head_bucket(Bucket=self._settings.bucket_name)
        except ClientError:
            self._client.create_bucket(Bucket=self._settings.bucket_name)

    def upload_file(
        self, local_path: Path, object_key: str, content_type: str | None = None
    ) -> str:
        extra_args: dict[str, str] = {}
        if content_type:
            extra_args["ContentType"] = content_type

        self._client.upload_file(
            str(local_path),
            self._settings.bucket_name,
            object_key,
            ExtraArgs=extra_args or None,
        )
        return object_key

    def download_file(self, object_key: str, destination_path: Path) -> Path:
        destination_path.parent.mkdir(parents=True, exist_ok=True)
        self._client.download_file(
            self._settings.bucket_name,
            object_key,
            str(destination_path),
        )
        return destination_path

    def delete_file(self, object_key: str) -> None:
        try:
            self._client.delete_object(Bucket=self._settings.bucket_name, Key=object_key)
        except ClientError as e:
            error_code = e.response.get("Error", {}).get("Code", "")
            if error_code in ("NoSuchKey", "404"):
                pass  # Object doesn't exist, nothing to delete
            else:
                raise

    def file_exists(self, object_key: str) -> bool:
        try:
            self._client.head_object(Bucket=self._settings.bucket_name, Key=object_key)
            return True
        except ClientError as e:
            error_code = e.response.get("Error", {}).get("Code", "")
            if error_code in ("NoSuchKey", "404", "InvalidArgument"):
                return False
            raise

    def iter_file_chunks(self, object_key: str, chunk_size: int = 1024 * 1024) -> Iterator[bytes]:
        response = self._client.get_object(Bucket=self._settings.bucket_name, Key=object_key)
        body = response["Body"]
        while True:
            chunk = body.read(chunk_size)
            if not chunk:
                break
            yield chunk
        body.close()

    def resolve_download_url(self, object_key: str) -> str | None:
        if self._settings.public_base_url is None:
            return None
        base = self._settings.public_base_url.rstrip("/")
        return f"{base}/{self._settings.bucket_name}/{object_key}"


def load_object_store_from_env() -> ObjectStore | None:
    endpoint_url = os.getenv("OBJECT_STORAGE_ENDPOINT", "").strip()
    access_key_id = os.getenv("OBJECT_STORAGE_ACCESS_KEY", "").strip()
    secret_access_key = os.getenv("OBJECT_STORAGE_SECRET_KEY", "").strip()
    bucket_name = os.getenv("OBJECT_STORAGE_BUCKET", "").strip()
    region_name = os.getenv("OBJECT_STORAGE_REGION", "us-east-1").strip() or "us-east-1"
    public_base_url = os.getenv("OBJECT_STORAGE_PUBLIC_BASE_URL", "").strip() or None

    if not all([endpoint_url, access_key_id, secret_access_key, bucket_name]):
        return None

    return ObjectStore(
        ObjectStorageSettings(
            endpoint_url=endpoint_url,
            access_key_id=access_key_id,
            secret_access_key=secret_access_key,
            bucket_name=bucket_name,
            region_name=region_name,
            public_base_url=public_base_url,
        )
    )

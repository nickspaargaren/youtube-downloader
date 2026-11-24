from typing import Literal

import msgspec

Format = Literal["video", "audio"]
Status = Literal["queued", "running", "done", "failed"]


class JobCreate(msgspec.Struct):
    url: str
    format: Format = "video"


class Job(msgspec.Struct):
    id: int
    url: str
    format: Format
    status: Status
    created_at: str
    progress: float = 0.0
    phase: str | None = None
    title: str | None = None
    thumbnail: str | None = None
    message: str | None = None
    detail: str | None = None


class JobEvent(msgspec.Struct):
    type: Literal["job", "job-removed", "library", "ping"]
    job: Job | None = None
    id: int | None = None


class LibraryItem(msgspec.Struct):
    name: str
    size: int
    thumbnail: str | None = None

import asyncio
from collections.abc import AsyncGenerator

import msgspec
from litestar import get
from litestar.channels import ChannelsPlugin
from litestar.channels.backends.memory import MemoryChannelsBackend
from litestar.response import ServerSentEvent, ServerSentEventMessage

from app import jobs
from app.models import Job, JobEvent

CHANNEL = "jobs"
HEARTBEAT_SECONDS = 15

channels = ChannelsPlugin(backend=MemoryChannelsBackend(), channels=[CHANNEL])


def publish(event: JobEvent) -> None:
    channels.publish(event, [CHANNEL])


def publish_job(job: Job) -> None:
    publish(JobEvent(type="job", job=msgspec.structs.replace(job)))


def publish_removed(job_id: int) -> None:
    publish(JobEvent(type="job-removed", id=job_id))


def publish_library() -> None:
    publish(JobEvent(type="library"))


async def heartbeat() -> None:
    while True:
        await asyncio.sleep(HEARTBEAT_SECONDS)
        publish(JobEvent(type="ping"))


def to_message(event: JobEvent) -> ServerSentEventMessage:
    if event.type == "ping":
        return ServerSentEventMessage(comment="ping")
    if event.type == "job":
        data = msgspec.json.encode(event.job)
    elif event.type == "job-removed":
        data = msgspec.json.encode({"id": event.id})
    else:
        data = b"{}"
    return ServerSentEventMessage(event=event.type, data=data.decode())


async def stream() -> AsyncGenerator[ServerSentEventMessage, None]:
    async with channels.start_subscription([CHANNEL]) as subscriber:
        snapshot = await asyncio.to_thread(jobs.list_jobs)
        yield ServerSentEventMessage(event="snapshot", data=msgspec.json.encode(snapshot).decode())
        async for payload in subscriber.iter_events():
            yield to_message(msgspec.json.decode(payload, type=JobEvent))


@get(
    "/api/events",
    summary="Live job and library updates",
    tags=["events"],
    description=(
        "Server-Sent Events stream. The first event is `snapshot` (JSON list of jobs). "
        "Then `job` (a Job), `job-removed` ({id}), `library` ({}), and a `ping` comment every 15 seconds."
    ),
)
async def events() -> ServerSentEvent:
    return ServerSentEvent(stream())

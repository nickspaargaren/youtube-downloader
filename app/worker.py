import asyncio
import json
import time
from asyncio.subprocess import PIPE, STDOUT

from app import events, jobs, ytdlp
from app.models import Job

wake = asyncio.Event()


PHASES = {
    "Merger": "Merging video and audio",
    "ExtractAudio": "Converting to mp3",
    "SponsorBlock": "Checking sponsor segments",
}


def parse_phase(line: str) -> str | None:
    if not line.startswith("["):
        return None
    return PHASES.get(line[1:line.find("]")])


def parse_progress(line: str) -> tuple[str | None, str | None, float] | None:
    if not line.startswith("PROG\t"):
        return None
    _, title, thumbnail, progress = line.split("\t", 3)
    data = json.loads(progress)
    total = data.get("total_bytes") or data.get("total_bytes_estimate") or 0
    percent = data.get("downloaded_bytes", 0) / total * 100 if total else 0.0
    return json.loads(title), json.loads(thumbnail), percent


async def run() -> None:
    while True:
        job = await asyncio.to_thread(jobs.next_queued)
        if job is None:
            await wake.wait()
            wake.clear()
            continue
        await process(job)
        for job_id in await asyncio.to_thread(jobs.trim):
            events.publish_removed(job_id)


async def process(job: Job) -> None:
    job.status = "running"
    job.progress = 0.0
    job.phase = None
    await asyncio.to_thread(jobs.mark_running, job.id)
    events.publish_job(job)
    await asyncio.to_thread(ytdlp.prune_archive)
    before = await asyncio.to_thread(ytdlp.media_names)
    try:
        proc = await asyncio.create_subprocess_exec(
            *ytdlp.command(job.url, job.format),
            stdout=PIPE,
            stderr=STDOUT,
        )
    except OSError:
        await finish(job, "failed", "yt-dlp isn't installed on the server.", None)
        return

    lines: list[str] = []
    last_write = 0.0
    try:
        async for raw in proc.stdout:
            line = raw.decode(errors="replace").rstrip("\n")
            lines.append(line)
            phase = parse_phase(line)
            if phase and phase != job.phase:
                job.phase = phase
                events.publish_job(job)
                continue
            progress = parse_progress(line)
            if progress is None:
                continue
            title, thumbnail, job.progress = progress
            job.phase = None
            if title:
                job.title = title
            if thumbnail:
                job.thumbnail = thumbnail
            events.publish_job(job)
            if time.monotonic() - last_write >= 1:
                await asyncio.to_thread(jobs.set_progress, job.id, job.progress, job.title, job.thumbnail)
                last_write = time.monotonic()
        code = await proc.wait()
    finally:
        if proc.returncode is None:
            proc.kill()

    if code == 0:
        saved = len(await asyncio.to_thread(ytdlp.media_names) - before)
        message = "Saved to your library." if saved else "Already in your library."
        await finish(job, "done", message, None)
    else:
        await finish(job, "failed", ytdlp.friendly_error(lines), ytdlp.last_error(lines) or None)


async def finish(job: Job, status: str, message: str, detail: str | None) -> None:
    if status == "done":
        await asyncio.to_thread(jobs.delete, job.id)
        events.publish_removed(job.id)
        events.publish_library()
        return
    job.status = status
    job.message = message
    job.detail = detail
    await asyncio.to_thread(jobs.finish, job.id, status, message, detail)
    events.publish_job(job)

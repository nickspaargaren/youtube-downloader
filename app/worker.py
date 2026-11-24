import asyncio
import json
import time
from asyncio.subprocess import PIPE, STDOUT

from app import jobs, ytdlp
from app.models import Job

wake = asyncio.Event()


def parse_progress(line: str) -> tuple[str | None, float] | None:
    if not line.startswith("PROG\t"):
        return None
    _, title, progress = line.split("\t", 2)
    data = json.loads(progress)
    total = data.get("total_bytes") or data.get("total_bytes_estimate") or 0
    percent = data.get("downloaded_bytes", 0) / total * 100 if total else 0.0
    return json.loads(title), percent


async def run() -> None:
    while True:
        job = await asyncio.to_thread(jobs.next_queued)
        if job is None:
            await wake.wait()
            wake.clear()
            continue
        await process(job)
        await asyncio.to_thread(jobs.trim)


async def process(job: Job) -> None:
    await asyncio.to_thread(jobs.mark_running, job.id)
    await asyncio.to_thread(ytdlp.prune_archive)
    before = await asyncio.to_thread(ytdlp.media_names)
    try:
        proc = await asyncio.create_subprocess_exec(
            *ytdlp.command(job.url, job.format),
            stdout=PIPE,
            stderr=STDOUT,
        )
    except OSError:
        await asyncio.to_thread(jobs.finish, job.id, "failed", "yt-dlp isn't installed on the server.", None)
        return

    lines: list[str] = []
    last_write = 0.0
    try:
        async for raw in proc.stdout:
            line = raw.decode(errors="replace").rstrip("\n")
            lines.append(line)
            progress = parse_progress(line)
            if progress is None:
                continue
            title, job.progress = progress
            if title:
                job.title = title
            if time.monotonic() - last_write >= 1:
                await asyncio.to_thread(jobs.set_progress, job.id, job.progress, job.title)
                last_write = time.monotonic()
        code = await proc.wait()
    finally:
        if proc.returncode is None:
            proc.kill()

    if code == 0:
        saved = len(await asyncio.to_thread(ytdlp.media_names) - before)
        message = "Saved to your library." if saved else "Already in your library."
        await asyncio.to_thread(jobs.finish, job.id, "done", message, None)
    else:
        await asyncio.to_thread(
            jobs.finish, job.id, "failed", ytdlp.friendly_error(lines), ytdlp.last_error(lines) or None
        )

import asyncio
import html
import json
from collections.abc import AsyncGenerator, AsyncIterator
from contextlib import asynccontextmanager, suppress
from pathlib import Path
from typing import Annotated, Any
from urllib.parse import quote

import msgspec
from litestar import Controller, Litestar, Response, delete, get, post
from litestar.enums import MediaType
from litestar.exceptions import HTTPException, NotFoundException, ValidationException
from litestar.openapi import OpenAPIConfig
from litestar.openapi.plugins import ScalarRenderPlugin
from litestar.params import FromPath, HeaderParameter, JSONBody, URLEncodedBody
from litestar.response import Stream
from litestar.static_files import create_static_files_router

from app import events, jobs, library, worker, ytdlp
from app.models import Job, JobCreate, LibraryItem
from app.page import PAGE
from app.settings import APP_VERSION, DOWNLOADS_DIR

STATIC_DIR = Path(__file__).parent / "static"


class DownloadForm(msgspec.Struct):
    url: str = ""
    format: str = "video"


class DeleteForm(msgspec.Struct):
    name: str = ""


def files_html() -> str:
    names = sorted(ytdlp.media_names())
    if not names:
        return "<p class=empty>Nothing here yet. Paste a link above to start.</p>"
    items = []
    for name in names:
        thumb = name[:-4] + ".jpg"
        img = (
            f'<img class=thumb src="/files/{quote(thumb)}" alt="" loading=lazy>'
            if (DOWNLOADS_DIR / thumb).is_file()
            else "<span class=thumb-empty></span>"
        )
        items.append(
            f'<li>{img}<a class=name href="/files/{quote(name)}">{html.escape(name)}</a> '
            f'<button class=delete data-name="{html.escape(name)}">Delete</button></li>'
        )
    return "<ul>" + "".join(items) + "</ul>"


def count_text() -> str:
    n = len(ytdlp.media_names())
    return f"{n} item{'' if n == 1 else 's'}"


@get("/", include_in_schema=False, media_type=MediaType.HTML, sync_to_thread=False)
def page() -> str:
    return PAGE.replace("{files}", files_html()).replace("{count}", count_text()).replace("{version}", APP_VERSION)


async def stream_download(proc: asyncio.subprocess.Process, before: set[str]) -> AsyncGenerator[str, None]:
    lines: list[str] = []
    try:
        async for raw in proc.stdout:
            line = raw.decode(errors="replace").rstrip("\n")
            lines.append(line)
            yield line + "\n"
    finally:
        if proc.returncode is None:
            proc.kill()
    code = await proc.wait()
    result: dict[str, Any] = {"exit": code, "saved": len(ytdlp.media_names() - before)}
    if code != 0:
        result["message"] = ytdlp.friendly_error(lines)
        result["detail"] = ytdlp.last_error(lines)
    yield f"\nRESULT:{json.dumps(result)}\n"


@post("/download", include_in_schema=False)
async def download(data: URLEncodedBody[DownloadForm]) -> Response[Any]:
    url = data.url.strip()
    if not ytdlp.is_youtube(url):
        return Response(
            "Enter a YouTube link, like https://www.youtube.com/watch?v=...",
            status_code=400,
            media_type=MediaType.TEXT,
        )
    ytdlp.prune_archive()
    before = ytdlp.media_names()
    try:
        proc = await asyncio.create_subprocess_exec(
            *ytdlp.command(url, data.format),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
        )
    except OSError:
        return Response("yt-dlp isn't installed on the server.", status_code=500, media_type=MediaType.TEXT)
    return Stream(stream_download(proc, before), media_type="text/plain; charset=utf-8")


@post("/delete", include_in_schema=False)
async def delete_legacy(data: URLEncodedBody[DeleteForm]) -> Response[str]:
    name = Path(data.name).name
    path = DOWNLOADS_DIR / name
    if not name.endswith((".mp4", ".mp3")) or not path.is_file():
        return Response("That file is no longer in the library.", status_code=404, media_type=MediaType.TEXT)
    try:
        for file in (name, name[:-4] + ".jpg"):
            if (DOWNLOADS_DIR / file).is_file():
                (DOWNLOADS_DIR / file).unlink()
    except OSError:
        return Response(
            "The file couldn't be deleted. Check the server's permissions.",
            status_code=500,
            media_type=MediaType.TEXT,
        )
    return Response("Deleted", status_code=200, media_type=MediaType.TEXT)


async def read_range(path: Path, start: int, length: int) -> AsyncGenerator[bytes, None]:
    with path.open("rb") as f:
        f.seek(start)
        while length > 0:
            chunk = f.read(min(1 << 20, length))
            if not chunk:
                break
            length -= len(chunk)
            yield chunk


@get("/files/{name:str}", include_in_schema=False)
async def serve_file(
    name: str,
    range_header: Annotated[str | None, HeaderParameter(name="Range")] = None,
) -> Stream:
    path = ytdlp.media_file(name)
    if path is None:
        raise NotFoundException()
    size = path.stat().st_size
    start, end, status = 0, size - 1, 200
    if range_header:
        first, last = range_header.removeprefix("bytes=").split("-")
        start = int(first) if first else size - int(last)
        end = min(int(last) if first and last else size - 1, size - 1)
        status = 206
    length = end - start + 1
    headers = {"Accept-Ranges": "bytes", "Content-Length": str(length)}
    if status == 206:
        headers["Content-Range"] = f"bytes {start}-{end}/{size}"
    types = {".jpg": "image/jpeg", ".mp3": "audio/mpeg"}
    return Stream(
        read_range(path, start, length),
        headers=headers,
        media_type=types.get(path.suffix, "video/mp4"),
        status_code=status,
    )


@asynccontextmanager
async def lifespan(app: Litestar) -> AsyncIterator[None]:
    await asyncio.to_thread(jobs.init)
    tasks = [asyncio.create_task(worker.run()), asyncio.create_task(events.heartbeat())]
    try:
        yield
    finally:
        for task in tasks:
            task.cancel()
        for task in tasks:
            with suppress(asyncio.CancelledError):
                await task


class JobsController(Controller):
    path = "/api/jobs"
    tags = ["jobs"]

    @post(summary="Queue a download", status_code=201, raises=[ValidationException])
    async def create_job(self, data: JSONBody[JobCreate]) -> Job:
        url = data.url.strip()
        if not ytdlp.is_youtube(url):
            raise ValidationException("Enter a YouTube link, like https://www.youtube.com/watch?v=...")
        job = await asyncio.to_thread(jobs.create, url, data.format)
        events.publish_job(job)
        worker.wake.set()
        return job

    @get(summary="List queued, running and recent finished jobs")
    async def list_jobs(self) -> list[Job]:
        return await asyncio.to_thread(jobs.list_jobs)

    @delete("/{job_id:int}", summary="Remove a finished job", raises=[NotFoundException, HTTPException])
    async def delete_job(self, job_id: FromPath[int]) -> None:
        result = await asyncio.to_thread(jobs.remove, job_id)
        if result is None:
            raise NotFoundException("That job no longer exists.")
        if result == "active":
            raise HTTPException(status_code=409, detail="Only finished jobs can be removed.")
        events.publish_removed(job_id)


class LibraryController(Controller):
    path = "/api/library"
    tags = ["library"]

    @get(summary="List media files in the library")
    async def list_library(self) -> list[LibraryItem]:
        return await asyncio.to_thread(library.items)

    @delete("/{name:str}", summary="Delete a media file and its thumbnail", status_code=204, raises=[NotFoundException])
    async def delete_item(self, name: str) -> None:
        removed = await asyncio.to_thread(library.remove, name)
        if not removed:
            raise NotFoundException("That file is no longer in the library.")
        events.publish_library()


app = Litestar(
    route_handlers=[
        page,
        download,
        delete_legacy,
        serve_file,
        JobsController,
        LibraryController,
        events.events,
        create_static_files_router(path="/static", directories=[STATIC_DIR]),
    ],
    lifespan=[lifespan],
    plugins=[events.channels],
    openapi_config=OpenAPIConfig(
        title="youtube-downloader",
        version=APP_VERSION,
        render_plugins=[ScalarRenderPlugin(path="/", js_url="/static/vendor/scalar.js")],
    ),
)

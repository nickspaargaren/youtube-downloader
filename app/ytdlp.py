import os
from pathlib import Path
from urllib.parse import urlparse

from app.settings import DOWNLOADS_DIR

ERROR_MESSAGES = [
    ("sign in to confirm your age", "This video is age-restricted, so it can't be downloaded."),
    ("private video", "This video is private."),
    ("members-only", "This video is only available to channel members."),
    ("video unavailable", "This video isn't available."),
    ("is unavailable", "This video isn't available."),
    ("unsupported url", "That link isn't supported. Paste a YouTube video link."),
    ("http error 429", "YouTube is limiting requests. Wait a few minutes and try again."),
    ("no space left on device", "The server is out of disk space."),
    ("unable to download", "Couldn't reach YouTube. Check the server's connection and try again."),
]


def media_names() -> set[str]:
    return {name for name in os.listdir(DOWNLOADS_DIR) if name.endswith((".mp4", ".mp3"))}


def prune_archive() -> None:
    path = DOWNLOADS_DIR / "archive.txt"
    if not path.is_file():
        return
    names = os.listdir(DOWNLOADS_DIR)
    lines = path.read_text().splitlines(keepends=True)
    keep = [line for line in lines if not (len(line.split()) == 2 and not any(f"[{line.split()[1]}]." in n for n in names))]
    if len(keep) != len(lines):
        path.write_text("".join(keep))


def is_youtube(url: str) -> bool:
    parts = urlparse(url)
    host = (parts.hostname or "").lower()
    return parts.scheme in ("http", "https") and (host in ("youtube.com", "youtu.be") or host.endswith(".youtube.com"))


def command(url: str, fmt: str) -> list[str]:
    if fmt == "audio":
        fmt_args = ["-x", "--audio-format", "mp3"]
    else:
        fmt_args = ["--merge-output-format", "mp4", "-S", "vcodec:h264,ext:mp4:m4a"]
    return [
        "yt-dlp", "--no-playlist", "--newline", "--remote-components", "ejs:github",
        *fmt_args,
        "--write-thumbnail", "--convert-thumbnails", "jpg",
        "--sponsorblock-mark", "all",
        "--download-archive", str(DOWNLOADS_DIR / "archive.txt"),
        "-P", str(DOWNLOADS_DIR), "-o", "%(title)s [%(id)s].%(ext)s",
        "--progress-template", "download:PROG\t%(info.title)j\t%(info.thumbnail)j\t%(progress)j",
        url,
    ]


def friendly_error(lines: list[str]) -> str:
    text = "\n".join(lines).lower()
    for needle, message in ERROR_MESSAGES:
        if needle in text:
            return message
    return "The download failed."


def last_error(lines: list[str]) -> str:
    errors = [line[len("ERROR:"):].strip() for line in lines if line.startswith("ERROR:")]
    return errors[-1][:240] if errors else ""


def media_file(name: str) -> Path | None:
    path = DOWNLOADS_DIR / os.path.basename(name)
    return path if path.is_file() else None

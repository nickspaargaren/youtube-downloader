import os

from app import ytdlp
from app.models import LibraryItem
from app.settings import DOWNLOADS_DIR


def items() -> list[LibraryItem]:
    result = []
    for name in sorted(ytdlp.media_names()):
        path = DOWNLOADS_DIR / name
        thumb = path.stem + ".jpg"
        result.append(
            LibraryItem(
                name=name,
                size=path.stat().st_size,
                thumbnail=thumb if (DOWNLOADS_DIR / thumb).is_file() else None,
            )
        )
    return result


def remove(name: str) -> bool:
    name = os.path.basename(name)
    path = DOWNLOADS_DIR / name
    if not name.endswith((".mp4", ".mp3")) or not path.is_file():
        return False
    for file in (path, path.with_suffix(".jpg")):
        if file.is_file():
            file.unlink()
    return True

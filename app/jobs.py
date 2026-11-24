import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timezone

from app.models import Format, Job
from app.settings import DOWNLOADS_DIR

KEEP_FINISHED = 50
ACTIVE = ("queued", "running")
DB_PATH = DOWNLOADS_DIR / "jobs.db"

SCHEMA = """
create table if not exists jobs (
    id integer primary key autoincrement,
    url text not null,
    format text not null,
    status text not null,
    progress real not null default 0,
    title text,
    thumbnail text,
    message text,
    detail text,
    created_at text not null
)
"""


@contextmanager
def _db() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def _job(row: sqlite3.Row) -> Job:
    return Job(
        id=row["id"],
        url=row["url"],
        format=row["format"],
        status=row["status"],
        progress=row["progress"],
        title=row["title"],
        thumbnail=row["thumbnail"],
        message=row["message"],
        detail=row["detail"],
        created_at=row["created_at"],
    )


def init() -> None:
    with _db() as db:
        db.execute(SCHEMA)
        columns = [row["name"] for row in db.execute("pragma table_info(jobs)")]
        if "thumbnail" not in columns:
            db.execute("alter table jobs add column thumbnail text")
        db.execute("update jobs set status = 'queued', progress = 0 where status = 'running'")


def create(url: str, fmt: Format) -> Job:
    now = datetime.now(timezone.utc).isoformat()
    with _db() as db:
        cur = db.execute(
            "insert into jobs (url, format, status, created_at) values (?, ?, 'queued', ?)",
            (url, fmt, now),
        )
        return _job(db.execute("select * from jobs where id = ?", (cur.lastrowid,)).fetchone())


def list_jobs() -> list[Job]:
    with _db() as db:
        rows = db.execute("select * from jobs where status in ('queued', 'running') order by id").fetchall()
        rows += db.execute(
            "select * from jobs where status in ('done', 'failed') order by id desc limit ?",
            (KEEP_FINISHED,),
        ).fetchall()
    return [_job(row) for row in rows]


def next_queued() -> Job | None:
    with _db() as db:
        row = db.execute("select * from jobs where status = 'queued' order by id limit 1").fetchone()
    return _job(row) if row else None


def remove(job_id: int) -> str | None:
    with _db() as db:
        row = db.execute("select status from jobs where id = ?", (job_id,)).fetchone()
        if row is None:
            return None
        if row["status"] in ACTIVE:
            return "active"
        db.execute("delete from jobs where id = ?", (job_id,))
        return "removed"


def delete(job_id: int) -> None:
    with _db() as db:
        db.execute("delete from jobs where id = ?", (job_id,))


def mark_running(job_id: int) -> None:
    with _db() as db:
        db.execute("update jobs set status = 'running', progress = 0 where id = ?", (job_id,))


def set_progress(job_id: int, progress: float, title: str | None, thumbnail: str | None) -> None:
    with _db() as db:
        db.execute(
            "update jobs set progress = ?, title = coalesce(?, title), thumbnail = coalesce(?, thumbnail) where id = ?",
            (progress, title, thumbnail, job_id),
        )


def finish(job_id: int, status: str, message: str, detail: str | None) -> None:
    with _db() as db:
        db.execute(
            "update jobs set status = ?, progress = case when ? = 'done' then 100 else progress end, "
            "message = ?, detail = ? where id = ?",
            (status, status, message, detail, job_id),
        )


def trim() -> list[int]:
    with _db() as db:
        rows = db.execute(
            "select id from jobs where status in ('done', 'failed') order by id desc limit -1 offset ?",
            (KEEP_FINISHED,),
        ).fetchall()
        ids = [row["id"] for row in rows]
        db.executemany("delete from jobs where id = ?", [(job_id,) for job_id in ids])
    return ids

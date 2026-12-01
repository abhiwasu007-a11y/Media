"""Local PDF book library: detect new PDFs in BOOK_LIBRARY, extract text, index pages for search.

Index = KNOWLEDGE_DATABASE/books.sqlite (books + FTS5 page index); page text also saved as
KNOWLEDGE_DATABASE/text/<sha256>.txt. A book is identified by its SHA-256, so a renamed or moved file is not
processed twice. Copyright/licence/source come from an optional sidecar ``<book>.meta.json``
({"licence": "...", "source": "...", "author": "...", "notes": "..."}); without it they are recorded as
"UNKNOWN (owner to fill)". Private books stay on the laptop: the storage root is outside the git repository.
"""

from __future__ import annotations

import json
import sqlite3
import time
from pathlib import Path

from . import config
from .backup import sha256

SCHEMA = """
create table if not exists books(sha256 text primary key, file text, title text, author text, pages int, bytes int,
  added_at text, licence text, source text, notes text, status text);
create virtual table if not exists page_text using fts5(sha256 unindexed, page unindexed, text);
"""


def _paths() -> tuple[Path, Path]:
    root = config.storage_root()
    if root is None:
        raise RuntimeError("AMW_STORAGE_ROOT is not set (local install only)")
    return root / "BOOK_LIBRARY", root / "KNOWLEDGE_DATABASE"


def db() -> sqlite3.Connection:
    _, kdb = _paths()
    c = sqlite3.connect(kdb / "books.sqlite")
    c.executescript(SCHEMA)
    return c


def scan(log=print) -> dict:
    """Index new PDFs; update the path of known ones. Returns counts."""
    from pypdf import PdfReader  # noqa: PLC0415 - optional dependency, only needed here

    lib, kdb = _paths()
    (kdb / "text").mkdir(exist_ok=True)
    c = db()
    known = {r[0]: r[1] for r in c.execute("select sha256, file from books")}
    out = {"new": 0, "moved": 0, "skipped": 0, "failed": 0}
    for pdf in sorted(lib.rglob("*")):
        if not pdf.is_file() or pdf.suffix.lower() != ".pdf":
            continue
        rel = pdf.relative_to(lib).as_posix()
        h = sha256(pdf)
        if h in known:
            if known[h] != rel:
                c.execute("update books set file=? where sha256=?", (rel, h))
                out["moved"] += 1
            else:
                out["skipped"] += 1
            continue
        side = pdf.with_suffix(".meta.json")
        meta = json.loads(side.read_text(encoding="utf-8")) if side.exists() else {}
        try:
            r = PdfReader(str(pdf))
            texts = [(p.extract_text() or "") for p in r.pages]
            info = r.metadata or {}
            title = (info.get("/Title") or "").strip() or pdf.stem
            author = meta.get("author") or (info.get("/Author") or "").strip()
            status = "indexed" if sum(len(t.strip()) for t in texts) > 50 else "no text (scanned? OCR needed)"
        except Exception as exc:  # noqa: BLE001 - a damaged PDF must not stop the scan
            log(f"FAILED {rel}: {type(exc).__name__}: {exc}")
            out["failed"] += 1
            continue
        (kdb / "text" / f"{h}.txt").write_text("\n\f\n".join(texts), encoding="utf-8")
        c.executemany("insert into page_text(sha256, page, text) values (?,?,?)", [(h, i + 1, t) for i, t in enumerate(texts)])
        c.execute(
            "insert into books values (?,?,?,?,?,?,?,?,?,?,?)",
            (
                h,
                rel,
                title,
                author,
                len(texts),
                pdf.stat().st_size,
                time.strftime("%Y-%m-%d %H:%M:%S"),
                meta.get("licence", "UNKNOWN (owner to fill)"),
                meta.get("source", "UNKNOWN (owner to fill)"),
                meta.get("notes", ""),
                status,
            ),
        )
        c.commit()
        log(f"indexed {rel}: {len(texts)} pages, {status}")
        out["new"] += 1
    c.commit()
    c.close()
    return out


def list_books() -> list[dict]:
    c = db()
    c.row_factory = sqlite3.Row
    rows = [dict(r) for r in c.execute("select * from books order by added_at desc")]
    c.close()
    return rows


def search(q: str, limit: int = 20) -> list[dict]:
    """Full-text search; returns book title, page and a short snippet."""
    terms = " ".join(f'"{w}"' for w in q.replace('"', " ").split() if w)
    if not terms:
        return []
    c = db()
    rows = c.execute(
        "select b.title, b.file, p.page, snippet(page_text, 2, '[', ']', ' … ', 18) from page_text p "
        "join books b on b.sha256 = p.sha256 where page_text match ? order by rank limit ?",
        (terms, limit),
    ).fetchall()
    c.close()
    return [{"title": t, "file": f, "page": pg, "snippet": s} for t, f, pg, s in rows]

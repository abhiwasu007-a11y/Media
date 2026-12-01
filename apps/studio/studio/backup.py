"""Backup, verify, restore and VPS import. Standard library only, same code on Windows, Linux and in the container.

A backup is one zip: every file under the root (except BACKUPS and the running pid) plus ``MANIFEST.sha256`` with a
SHA-256 per file. Restore re-checks every checksum and refuses a non-empty target unless ``force`` is given.
Backups contain settings.json (provider keys): keep them private, never upload to GitHub.
"""

from __future__ import annotations

import hashlib
import shutil
import tarfile
import time
import zipfile
from pathlib import Path, PurePosixPath

STORED = {".mp4", ".wav", ".mp3", ".m4a", ".jpg", ".jpeg", ".png", ".webp", ".zip", ".gz", ".pdf"}  # already compressed
SKIP_DIRS = {"BACKUPS"}
MANIFEST = "MANIFEST.sha256"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _files(root: Path):
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if p.is_file() and rel.parts[0] not in SKIP_DIRS and p.name not in ("studio.pid", ".write_test"):
            yield p, rel.as_posix()


def create(root: Path, out_dir: Path | None = None) -> Path:
    root = root.resolve()
    out_dir = (out_dir or root / "BACKUPS").resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"amw_backup_{time.strftime('%Y%m%d_%H%M%S')}.zip"
    tmp = out.with_suffix(".partial")
    lines = []
    with zipfile.ZipFile(tmp, "w", allowZip64=True) as z:
        for p, rel in _files(root):
            comp = zipfile.ZIP_STORED if p.suffix.lower() in STORED else zipfile.ZIP_DEFLATED
            z.write(p, rel, compress_type=comp)
            lines.append(f"{sha256(p)}  {rel}")
        z.writestr(MANIFEST, "\n".join(lines) + "\n")
    tmp.replace(out)
    (out.with_suffix(".zip.sha256")).write_text(f"{sha256(out)}  {out.name}\n")
    print(f"backup: {out} ({len(lines)} files)")
    return out


def _safe(rel: str) -> str:
    pp = PurePosixPath(rel)
    if pp.is_absolute() or ".." in pp.parts or ":" in pp.parts[0]:
        raise ValueError(f"unsafe path in backup: {rel}")
    return rel


def verify(zip_path: Path) -> int:
    """Re-hash every member against the manifest. Returns the number of files checked; raises on any mismatch."""
    side = zip_path.with_suffix(".zip.sha256")
    if side.exists() and side.read_text().split()[0] != sha256(zip_path):
        raise ValueError("zip checksum differs from its .sha256 file (incomplete copy?)")
    with zipfile.ZipFile(zip_path) as z:
        expected = dict(
            (ln.split("  ", 1)[1], ln.split("  ", 1)[0]) for ln in z.read(MANIFEST).decode().splitlines() if ln.strip()
        )
        for rel, h in expected.items():
            d = hashlib.sha256()
            with z.open(_safe(rel)) as f:
                for b in iter(lambda: f.read(1 << 20), b""):
                    d.update(b)
            if d.hexdigest() != h:
                raise ValueError(f"checksum mismatch: {rel}")
    print(f"verified: {len(expected)} files OK")
    return len(expected)


def restore(zip_path: Path, root: Path, force: bool = False) -> int:
    root = root.resolve()
    n = verify(zip_path)
    if root.exists() and any(p for p, _ in _files(root)) and not force:
        raise SystemExit(f"{root} already holds files; use --force to restore over them (make a backup first)")
    with zipfile.ZipFile(zip_path) as z:
        for m in z.infolist():
            if m.filename == MANIFEST or m.is_dir():
                continue
            dest = root / _safe(m.filename)
            dest.parent.mkdir(parents=True, exist_ok=True)
            with z.open(m) as src, dest.open("wb") as dst:
                shutil.copyfileobj(src, dst)
    print(f"restored {n} files into {root}")
    return n


def import_vps(archive: Path, root: Path, checksum_file: Path | None = None) -> int:
    """Import the VPS data folder (tar.gz made by the VPS export command in docs/local/LOCAL_MIGRATION_PLAN.md) into
    <root>/DATABASE/studio. Verifies the archive's SHA-256 when its .sha256 file is given or sits next to it."""
    side = checksum_file or Path(str(archive) + ".sha256")
    if side.exists():
        if side.read_text().split()[0] != sha256(archive):
            raise ValueError("archive checksum differs from the VPS .sha256 file (incomplete download?)")
        print("archive checksum OK")
    else:
        print("WARNING: no .sha256 file next to the archive; integrity not checked")
    dest = root.resolve() / "DATABASE" / "studio"
    if dest.exists() and any(dest.iterdir()):
        raise SystemExit(f"{dest} is not empty; move it aside first")
    dest.mkdir(parents=True, exist_ok=True)
    n = 0
    with tarfile.open(archive, "r:gz") as t:
        for m in t.getmembers():
            parts = PurePosixPath(m.name).parts
            if not m.isfile() or len(parts) < 2:  # members are data/...; links and devices are skipped
                continue
            rel = _safe("/".join(parts[1:]))
            out = dest / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            with t.extractfile(m) as src, out.open("wb") as dst:  # type: ignore[union-attr]
                shutil.copyfileobj(src, dst)
            n += 1
    print(f"imported {n} files from the VPS into {dest}")
    return n

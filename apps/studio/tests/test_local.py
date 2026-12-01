"""Local-first migration: storage layout, backup/verify/restore, VPS import, PDF library. No network, no paid API."""

import hashlib
import io
import tarfile
import zipfile

import pytest

from studio import backup, books, config, local


def _pdf(text: str) -> bytes:
    """Minimal one-page PDF with real text (Helvetica), enough for pypdf text extraction."""
    content = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode()
    objs = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length %d >>\nstream\n" % len(content) + content + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out, offs = io.BytesIO(), []
    out.write(b"%PDF-1.4\n")
    for i, o in enumerate(objs, 1):
        offs.append(out.tell())
        out.write(b"%d 0 obj\n" % i + o + b"\nendobj\n")
    x = out.tell()
    out.write(b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1))
    for o in offs:
        out.write(b"%010d 00000 n \n" % o)
    out.write(b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, x))
    return out.getvalue()


@pytest.fixture
def root(tmp_path, monkeypatch):
    monkeypatch.setenv("AMW_STORAGE_ROOT", str(tmp_path / "AMW_MEDIA_FACTORY_DATA"))
    monkeypatch.delenv("AMW_STUDIO_DATA", raising=False)
    return config.storage_root()


def test_layout_and_data_dir(root):
    assert all((root / d).is_dir() for d in config.STORAGE_DIRS)
    assert config.data_dir() == root / "DATABASE" / "studio"


def test_backup_verify_restore(root, tmp_path):
    (config.jobs_dir() / "j1").mkdir()
    (config.jobs_dir() / "j1" / "job.json").write_text('{"title": "x"}')
    (root / "AUDIO" / "a.wav").write_bytes(b"RIFF" + bytes(1000))
    z = backup.create(root)
    assert backup.verify(z) == 2
    target = tmp_path / "restored"
    assert backup.restore(z, target) == 2
    assert (target / "DATABASE" / "studio" / "jobs" / "j1" / "job.json").read_text() == '{"title": "x"}'
    with pytest.raises(SystemExit):  # non-empty target needs --force
        backup.restore(z, target)
    bad = tmp_path / "bad.zip"  # tampered member -> refused
    with zipfile.ZipFile(z) as src, zipfile.ZipFile(bad, "w") as dst:
        for m in src.infolist():
            data = src.read(m)
            dst.writestr(m, b"tampered" if m.filename.endswith(".wav") else data)
    with pytest.raises(ValueError, match="checksum mismatch"):
        backup.verify(bad)


def test_import_vps(root, tmp_path):
    arc = tmp_path / "studio-data.tar.gz"
    with tarfile.open(arc, "w:gz") as t:
        for name, data in {"data/settings.json": b"{}", "data/jobs/j2/job.json": b'{"a":1}', "data/queue.json": b"[]"}.items():
            ti = tarfile.TarInfo(name)
            ti.size = len(data)
            t.addfile(ti, io.BytesIO(data))
    (tmp_path / "studio-data.tar.gz.sha256").write_text(hashlib.sha256(arc.read_bytes()).hexdigest() + "  x\n")
    assert backup.import_vps(arc, root) == 3
    assert (config.data_dir() / "jobs" / "j2" / "job.json").exists()


def test_books_scan_dedupe_search(root):
    (root / "BOOK_LIBRARY" / "a.pdf").write_bytes(_pdf("Seneca wrote about the shortness of life and time"))
    assert books.scan(log=lambda *_: None)["new"] == 1
    (root / "BOOK_LIBRARY" / "sub").mkdir()
    (root / "BOOK_LIBRARY" / "a.pdf").rename(root / "BOOK_LIBRARY" / "sub" / "a.pdf")
    r = books.scan(log=lambda *_: None)
    assert r["new"] == 0 and r["moved"] == 1  # same SHA-256: not processed twice
    b = books.list_books()[0]
    assert b["file"] == "sub/a.pdf" and b["licence"].startswith("UNKNOWN")
    assert books.search("shortness")[0]["page"] == 1


def test_local_env_roundtrip(tmp_path, monkeypatch):
    f = tmp_path / "local.env"
    local.write_env({"AMW_X_TEST": "1"}, f)
    monkeypatch.delenv("AMW_X_TEST", raising=False)
    monkeypatch.setenv("AMW_ENV_FILE", str(f))
    local.load_env()
    import os

    assert os.environ["AMW_X_TEST"] == "1"

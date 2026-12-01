# Migration validation report

## 1. Tested in the development container (Linux), 2026-12-01: measured results

| Check | Result |
|---|---|
| Unit tests (`pytest -q tests`, 14 incl. 5 new local tests) | 14 passed |
| Lint (ruff) | passed |
| Setup → `check` | RESULT: OK (Python, FFmpeg, storage, packages, port, no VPS dependency) |
| Start → `/healthz`, dashboard, job page | 200, 200, 200 |
| Bind | answers on 127.0.0.1 only; the machine's other address refused the connection |
| PDF import + search | test PDF indexed, search hit on page 1; renamed/moved PDF not re-processed (test) |
| Existing job (sample #1 copy) | opens; 480p export rendered locally: 529.4 s, decoded with 0 errors |
| Backup → verify | 22 files, all SHA-256 OK; tampered file detected (test) |
| Stop → start | data persisted, job and book visible after restart |
| Restore into an empty folder | 22 files, file list identical to the source |
| VPS archive import | tar.gz with checksum imported into DATABASE/studio (test with a sample archive) |
| Paid APIs | none called |

## 2. Not yet tested: the Windows laptop (owner)

The migration is **not** confirmed until these pass on the laptop: SETUP_WINDOWS.bat; CHECK_SYSTEM shows
RESULT OK; START opens the dashboard; RESTORE of the real VPS archive; old jobs visible; a 480p export of one old
job plays; Books scan of one real PDF; BACKUP + verify; STOP and START again. Windows-specific risks: winget
missing, PATH refresh after installs (the script asks for a re-run), antivirus blocking `pythonw.exe`.

## 3. Not migrated

The real VPS data (needs the owner's export, `VPS_CLEANUP_PLAN.md` §2). VPS deletion has **not** happened.

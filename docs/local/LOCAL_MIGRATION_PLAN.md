# Local migration plan: AMW Media Factory from the VPS to the Windows laptop

Architecture (owner brief 2026-12-01, permanent): **Local First, Cloud AI Assisted, no Media Factory VPS
dependency.** The app is the existing `apps/studio` (FastAPI dashboard + one worker + FFmpeg). Nothing was rebuilt.

## 1. Audit of the existing implementation (repository)

| Item | Finding |
|---|---|
| Services | One Compose project in the VPS install folder: `studio` (app) + an optional Cloudflare tunnel container (`quick` or `named` profile). Nothing else belongs to Media Factory. |
| Data | Bind mount `./data` in the install folder: `settings.json` (provider keys, 0600), `queue.json`, `jobs/<id>/` (scripts, audio, pictures, renders, ledgers), audit log, model cache. No database server, no named Docker volume. |
| Config | `.env` in the install folder: dashboard password, server limits, tunnel token. |
| Schedules / proxy | `deploy.sh` creates no cron entry, systemd unit or nginx file; access is through the tunnel. Verify with the read-only audit in `VPS_CLEANUP_PLAN.md` §1. |
| Book library | The studio had none; the book texts live in the separate private knowledge-library repository (untouched). A local PDF library is added (below). |
| Uncommitted code | None: the VPS install is a copy of a pushed commit; the repository is authoritative. |
| VPS CPU/RAM/disk | Must be measured on the VPS by the owner (read-only block, `VPS_CLEANUP_PLAN.md` §1) → `VPS_RESOURCE_REPORT.md`. |

## 2. What changed for the local install (minimal)

- `AMW_STORAGE_ROOT` (internal drive or external SSD/HDD) with the 18 folders of the brief; studio state lives in
  `DATABASE/studio` (same files as the VPS `data` folder), so one backup covers everything.
- `local.env` settings file next to the app (git-ignored); dashboard bound to **127.0.0.1**; market-hours guard off.
- `python -m studio` commands: `setup`, `serve`, `stop`, `check`, `backup`, `verify`, `restore`, `import-vps`, `books-scan`.
- Local PDF library: new PDFs in `BOOK_LIBRARY` are found at start and on "Scan"; SHA-256 prevents processing a
  book twice (rename/move only updates the path); text in `KNOWLEDGE_DATABASE/text`, full-text search in
  `KNOWLEDGE_DATABASE/books.sqlite`; licence/source from an optional `<book>.meta.json`, else "UNKNOWN (owner to fill)".
- Windows scripts in `apps/studio/windows/` (setup, start, stop, update, backup, restore, check).
- Container behaviour unchanged (compose sets `AMW_BIND=0.0.0.0` inside the container as before).
- Interrupted jobs resume on start (existing persistent queue). Folders such as DIGITAL_ACTORS, VOICE_LIBRARY,
  LOCATIONS are created now and filled by the feature-film modules when they are built (`docs/v4/FEATURE_FILM_PLAN.md`).

## 3. Steps (owner)

1. On the VPS: run the read-only audit (`VPS_CLEANUP_PLAN.md` §1) and send the output.
2. On the VPS: export the data (`VPS_CLEANUP_PLAN.md` §2) → `amw-studio-data.tar.gz` + `.sha256`.
3. On the laptop: install (`WINDOWS_SETUP_GUIDE.md`), copy the two files, run RESTORE with the `.tar.gz`
   (checksum verified, imported into `DATABASE/studio`).
4. On the laptop: run the acceptance list (`MIGRATION_VALIDATION_REPORT.md` §2) and report results.
5. Only then, with the owner's written OK of the scope: VPS removal (`VPS_CLEANUP_PLAN.md` §3) and the resource
   report (`VPS_RESOURCE_REPORT.md`).

No paid generation is started by any of these steps. Keys travel only inside the private backup file.

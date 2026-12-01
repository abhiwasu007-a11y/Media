"""CLI: python -m studio <command>

serve                         start the dashboard (localhost by default)
stop                          stop the dashboard started by serve
check                         system check (no paid API calls)
setup <data_dir> <password>   write local.env and create the storage folders
run <job_dir> [from_stage]    run one job in the foreground
books-scan                    index new PDFs in BOOK_LIBRARY
backup [out_dir]              zip the storage root with SHA-256 manifest (into BACKUPS by default)
verify <backup.zip>           re-check every checksum of a backup
restore <backup.zip> [--force] restore a backup into the storage root
import-vps <data.tar.gz>      import the old VPS data folder into DATABASE/studio
"""

import os
import sys
from pathlib import Path

from . import local


def _root() -> Path:
    from . import config

    r = config.storage_root()
    if r is None:
        raise SystemExit("AMW_STORAGE_ROOT is not set: run SETUP_WINDOWS.bat (or python -m studio setup ...) first")
    return r


def main() -> int:  # noqa: PLR0911
    local.load_env()
    a = sys.argv[1:]
    cmd = a[0] if a else ""
    if cmd == "run" and len(a) >= 2:
        from . import pipeline

        return 0 if pipeline.run(Path(a[1]).resolve(), a[2] if len(a) > 2 else None) else 1
    if cmd == "serve":
        import uvicorn

        local.write_pid()
        from . import config

        root = config.storage_root()
        if root is not None:  # local install: no console window, so everything goes to LOGS/studio.log
            log = (root / "LOGS" / "studio.log").open("a", encoding="utf-8", buffering=1)
            sys.stdout = sys.stderr = log
        # localhost by default; the old container sets AMW_BIND=0.0.0.0 and publishes on host loopback only
        host = os.environ.get("AMW_BIND", "127.0.0.1")
        uvicorn.run("studio.web:app", host=host, port=int(os.environ.get("AMW_INTERNAL_PORT", "8080")))
        return 0
    if cmd == "stop":
        return local.stop()
    if cmd == "check":
        return local.check()
    if cmd == "setup":
        if len(a) >= 3:
            local.setup(a[1], a[2], a[3] if len(a) > 3 else "8080")
            return 0
        import getpass

        default = str(Path.home() / "AMW_MEDIA_FACTORY_DATA")
        d = input(f"Data folder (internal drive or external SSD) [{default}]: ").strip().strip('"') or default
        while True:
            pw = getpass.getpass("Dashboard password (10+ characters, not shown): ")
            if len(pw) >= 10 and pw == getpass.getpass("Type it again: "):
                break
            print("too short or not the same, try again")
        local.setup(d, pw)
        return 0
    if cmd == "books-scan":
        from . import books

        print(books.scan())
        return 0
    if cmd in ("backup", "verify", "restore", "import-vps"):
        from . import backup

        if cmd == "backup":
            backup.create(_root(), Path(a[1]) if len(a) > 1 else None)
        elif cmd == "verify" and len(a) > 1:
            backup.verify(Path(a[1]))
        elif cmd == "restore" and len(a) > 1 and a[1].lower().endswith((".tar.gz", ".tgz")):
            backup.import_vps(Path(a[1]), _root())
        elif cmd == "restore" and len(a) > 1:
            backup.restore(Path(a[1]), _root(), force="--force" in a)
        elif cmd == "import-vps" and len(a) > 1:
            backup.import_vps(Path(a[1]), _root())
        else:
            print(__doc__)
            return 2
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())

"""Local-first (Windows laptop) helpers: settings file, process id, stop, system check.

The settings file ``local.env`` (next to this package's parent folder, created by SETUP_WINDOWS.bat) holds
plain KEY=VALUE lines. It is never committed (.gitignore). Values already in the environment win.
"""

from __future__ import annotations

import os
import shutil
import signal
import socket
import sys
from pathlib import Path

from . import config

APP_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = APP_DIR / "local.env"


def load_env(path: Path | None = None) -> Path | None:
    f = Path(os.environ.get("AMW_ENV_FILE", "")) if os.environ.get("AMW_ENV_FILE") else (path or ENV_FILE)
    if not f.exists():
        return None
    for line in f.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"'))
    return f


def write_env(values: dict[str, str], path: Path = ENV_FILE) -> None:
    old = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                old[k.strip()] = v.strip()
    old.update(values)
    body = "# AMW Media Factory local settings. Private: never commit or share this file.\n"
    body += "".join(f"{k}={v}\n" for k, v in old.items())
    path.write_text(body, encoding="utf-8")
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass


def _pid_file() -> Path:
    root = config.storage_root()
    return (root / "LOGS" if root else config.data_dir()) / "studio.pid"


def write_pid() -> None:
    _pid_file().write_text(str(os.getpid()))


def stop() -> int:
    f = _pid_file()
    if not f.exists():
        print("not running (no pid file)")
        return 0
    try:
        pid = int(f.read_text().strip())
        os.kill(pid, signal.SIGTERM)  # Windows: TerminateProcess. The queue resumes interrupted jobs on next start.
        print(f"stopped process {pid}")
    except (ValueError, ProcessLookupError, OSError) as exc:
        print(f"process already gone ({type(exc).__name__})")
    f.unlink(missing_ok=True)
    return 0


def setup(data_path: str, password: str, port: str = "8080") -> None:
    """Called by SETUP_WINDOWS.bat. Never prints the password."""
    if len(password) < 10:
        raise SystemExit("password must have at least 10 characters")
    write_env(
        {
            "AMW_STORAGE_ROOT": str(Path(data_path).expanduser().resolve()),
            "AMW_BIND": "127.0.0.1",
            "AMW_INTERNAL_PORT": port,
            "AMW_DASHBOARD_USER": "owner",
            "AMW_DASHBOARD_PASSWORD": password,
            "AMW_BLOCK_MARKET_HOURS": "0",  # the trading app is not on the laptop
        }
    )
    os.environ["AMW_STORAGE_ROOT"] = str(Path(data_path).expanduser().resolve())
    print(f"settings saved to {ENV_FILE}; storage folders created under {config.storage_root()}")


def check() -> int:
    """CHECK_SYSTEM.bat: prints OK/FAIL lines; exit code 1 when a required item fails. No paid API is called."""
    fails = 0

    def line(ok: bool, what: str, detail: str = "", required: bool = True) -> None:
        nonlocal fails
        fails += (not ok) and required
        print(f"[{'OK' if ok else ('FAIL' if required else 'WARN')}] {what}{(': ' + detail) if detail else ''}")

    line(sys.version_info >= (3, 11), "Python 3.11+", sys.version.split()[0])
    for tool in ("ffmpeg", "ffprobe"):
        line(bool(shutil.which(tool)), tool, shutil.which(tool) or "not found in PATH (run SETUP_WINDOWS.bat)")
    envf = Path(os.environ["AMW_ENV_FILE"]) if os.environ.get("AMW_ENV_FILE") else ENV_FILE
    line(envf.exists(), "settings file", str(envf))
    root = config.storage_root()
    line(root is not None, "storage root", str(root) if root else "AMW_STORAGE_ROOT not set")
    if root:
        try:
            t = root / "LOGS" / ".write_test"
            t.write_text("ok")
            t.unlink()
            line(True, "storage writable")
        except OSError as exc:
            line(False, "storage writable", str(exc))
        free = shutil.disk_usage(root).free / 1e9
        line(free > 20, "free disk on storage drive", f"{free:.1f} GB (20 GB or more recommended)", required=False)
    line(bool(os.environ.get("AMW_DASHBOARD_PASSWORD")), "dashboard password set")
    for mod in ("fastapi", "uvicorn", "PIL", "numpy", "cv2", "anthropic", "pypdf"):
        try:
            __import__(mod)
            line(True, f"python package {mod}")
        except Exception as exc:  # noqa: BLE001
            line(False, f"python package {mod}", type(exc).__name__)
    port = int(os.environ.get("AMW_INTERNAL_PORT", "8080"))
    with socket.socket() as s:
        busy = s.connect_ex(("127.0.0.1", port)) == 0
    line(True, f"port {port}", "in use (dashboard running?)" if busy else "free")
    keys = [k for k, _, kind, _, _ in config.FIELDS if kind == "secret"]
    have = [k for k in keys if config.get(k)]
    line(True, "provider keys saved", f"{len(have)} of {len(keys)} (names only, values never shown)")
    line(True, "VPS dependency", "none (local storage, localhost dashboard)")
    print("RESULT:", "OK" if not fails else f"{fails} required item(s) failed")
    return 1 if fails else 0

"""Standalone launcher for Nalanda Strategic Crucible (App 1: 4-Game Strategy Suite) on port 8781 with Chrome --app auto-start and server auto-close lifecycle."""

from __future__ import annotations

import os
import secrets
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

DEFAULT_PORT = 8781


def _resolve_app_root() -> Path:
    env_root = os.environ.get("NALANDA_STUDIO_ROOT", "").strip()
    if env_root:
        p = Path(env_root).expanduser().resolve()
        if (p / "backend").is_dir():
            return p

    if getattr(sys, "frozen", False):
        exe_dir = Path(sys.executable).resolve().parent
        if (exe_dir / "backend").is_dir():
            return exe_dir
        marker = exe_dir / "studio_root.txt"
        if marker.is_file():
            p = Path(marker.read_text(encoding="utf-8").strip()).expanduser().resolve()
            if (p / "backend").is_dir():
                return p
    else:
        here = Path(__file__).resolve().parent.parent
        if (here / "backend").is_dir():
            return here

    try:
        import _build_meta  # type: ignore[import-not-found]

        p = Path(getattr(_build_meta, "DEFAULT_APP_ROOT", "")).expanduser().resolve()
        if (p / "backend").is_dir():
            return p
    except Exception:
        pass

    return Path.cwd().resolve()


def _resolve_private_dir() -> Path:
    raw = os.environ.get("NKE_PRIVATE_DIR", "").strip()
    p = Path(raw).expanduser().resolve() if raw else (Path.home() / ".nke_private")
    p.mkdir(parents=True, exist_ok=True)
    (p / "sessions").mkdir(parents=True, exist_ok=True)
    (p / "logs").mkdir(parents=True, exist_ok=True)
    return p


def _ensure_auth_token(private_dir: Path) -> str:
    token_path = private_dir / ".auth_token"
    if token_path.is_file():
        tok = token_path.read_text(encoding="utf-8").strip()
        if tok:
            return tok
    tok = secrets.token_hex(32)
    token_path.write_text(tok, encoding="utf-8")
    return tok


def _resolve_port(private_dir: Path) -> int:
    env_port = os.environ.get("STUDIO_PORT", "").strip()
    if env_port.isdigit():
        return int(env_port)
    return DEFAULT_PORT


def _is_server_ready(port: int) -> bool:
    url = f"http://127.0.0.1:{port}/api/health"
    try:
        with urllib.request.urlopen(url, timeout=1.5) as resp:
            return resp.status in (200, 401)
    except urllib.error.HTTPError as exc:
        return exc.code in (200, 401)
    except Exception:
        return False


def _find_chrome_executable() -> str | None:
    candidates = [
        os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%LocalAppData%\Google\Chrome\Application\chrome.exe"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome") or "",
        shutil.which("chromium") or "",
        shutil.which("chrome") or "",
    ]
    for c in candidates:
        if c and Path(c).is_file():
            return str(Path(c))
    return None


def _launch_browser(url: str) -> subprocess.Popen[bytes] | None:
    chrome_exe = _find_chrome_executable()
    if chrome_exe:
        try:
            return subprocess.Popen([chrome_exe, f"--app={url}"])
        except Exception:
            pass
    webbrowser.open(url)
    return None


def main() -> int:
    app_root = _resolve_app_root()
    private_dir = _resolve_private_dir()
    token = _ensure_auth_token(private_dir)
    port = _resolve_port(private_dir)
    bootstrap_url = f"http://127.0.0.1:{port}/auth/bootstrap?token={token}"

    if _is_server_ready(port):
        _launch_browser(bootstrap_url)
        return 0

    venv_python = app_root / ".venv" / "Scripts" / "python.exe"
    python_exe = str(venv_python) if venv_python.is_file() else sys.executable

    log_path = private_dir / "logs" / "nalanda_app1_strategy_8781.log"
    creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    with log_path.open("ab") as log_file:
        server_proc = subprocess.Popen(
            [
                python_exe,
                "-m",
                "uvicorn",
                "backend.server:app",
                "--host",
                "127.0.0.1",
                "--port",
                str(port),
            ],
            cwd=str(app_root),
            stdout=log_file,
            stderr=log_file,
            creationflags=creation_flags,
        )

    for _ in range(60):
        if _is_server_ready(port):
            break
        time.sleep(0.5)

    _launch_browser(bootstrap_url)
    # Server lifespan watchdog automatically shuts down server_proc when the browser window closes
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

import os
import shutil
import subprocess
import sys
import threading
import time
import webbrowser
import uvicorn

# Prevent uvicorn crash when running with PyInstaller --noconsole (stdout/stderr are None)
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")

# Ensure bundled root is importable under PyInstaller --onefile
if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
    os.chdir(os.path.dirname(sys.executable))
    if sys._MEIPASS not in sys.path:
        sys.path.insert(0, sys._MEIPASS)

from backend.main import app  # noqa: E402


def _find_app_browser():
    """Find Edge or Chrome executable on Windows to open in standalone --app window mode."""
    candidates = [
        shutil.which("msedge"),
        shutil.which("chrome"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    for path in candidates:
        if path and os.path.exists(path):
            return path
    return None


def _open_app_window(url: str):
    time.sleep(1.5)
    browser = _find_app_browser()
    if browser:
        try:
            subprocess.Popen(
                [browser, f"--app={url}", "--window-size=1280,800"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            return
        except Exception:
            pass
    webbrowser.open(url)


def main():
    port = int(os.getenv("PORT", "8000"))
    url = f"http://127.0.0.1:{port}"
    threading.Thread(target=_open_app_window, args=(url,), daemon=True).start()
    uvicorn.run(app, host="0.0.0.0", port=port, log_level="warning", use_colors=False)


if __name__ == "__main__":
    main()

import os
import subprocess
import threading
import uuid
from pathlib import Path

import webview
from webview.dom import DOMEventHandler

from . import __version__
from .base import BaseApi, Config, start
from .encoder import MB, Cancelled, Encoder, plan, probe
from .shell import SYSTEM32

KINDS = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v", ".wmv", ".flv", ".ts", ".mts", ".m2ts", ".3gp", ".mpg", ".mpeg"}


class Api(BaseApi):
    def __init__(self, config):
        super().__init__(config, __version__)
        self._jobs = []
        self._lock = threading.Lock()
        self._wake = threading.Event()
        self._encoder = None
        self._closed = False
        threading.Thread(target=self._work, daemon=True).start()

    def _extra(self):
        return {"target": self._config["target"], "jobs": self.jobs()}

    def jobs(self):
        with self._lock:
            return [{k: v for k, v in j.items() if k not in ("path", "out")} for j in self._jobs]

    def set_target(self, mb):
        if isinstance(mb, (int, float)) and 1 <= mb <= 4000:
            self._config.set("target", int(mb))

    def choose(self):
        kinds = " ".join(f"*{k}" for k in sorted(KINDS)).replace(" ", ";")
        self._add(self._window.create_file_dialog(webview.FileDialog.OPEN, allow_multiple=True, file_types=(f"Video ({kinds})",)) or ())

    def _add(self, paths):
        target = self._config["target"]
        with self._lock:
            for path in map(Path, paths):
                known = path.suffix.lower() in KINDS and path.is_file()
                self._jobs.append({
                    "id": uuid.uuid4().hex, "path": str(path), "name": path.name, "target": target, "progress": 0,
                    "before": path.stat().st_size if known else 0, "after": 0, "side": 0, "out": "",
                    "status": "waiting" if known else "failed", "why": "" if known else "kind",
                })
        self._wake.set()

    def _dropped(self, event):
        files = (event.get("dataTransfer") or {}).get("files") or []
        self._add([f["pywebviewFullPath"] for f in files if f.get("pywebviewFullPath")])

    def _work(self):
        while not self._closed:
            with self._lock:
                job = next((j for j in self._jobs if j["status"] == "waiting"), None)
                if job:
                    job["status"] = "working"
                    self._encoder = Encoder()
                else:
                    self._wake.clear()
            if job:
                self._shrink(job)
            else:
                self._wake.wait()

    def _shrink(self, job):
        target = job["target"] * MB
        try:
            if job["before"] <= target:
                job["status"] = "small"
                return
            info = probe(job["path"])
            if not info:
                job.update(status="failed", why="read")
                return
            choice = plan(info, target)
            if not choice:
                job.update(status="failed", why="long")
                return
            job["side"] = choice["side"]
            out = self._encoder.shrink(job["path"], target, info, choice, lambda p: job.update(progress=round(p, 3)))
            job.update(status="done", progress=1, out=str(out), after=out.stat().st_size)
        except Cancelled:
            job["status"] = "cancelled"
        except PermissionError:
            job.update(status="failed", why="write")
        except (OSError, RuntimeError, subprocess.SubprocessError):
            job.update(status="failed", why="encode")

    def cancel(self, job_id):
        with self._lock:
            job = next((j for j in self._jobs if j["id"] == job_id), None)
            if not job:
                return
            if job["status"] == "waiting":
                job["status"] = "cancelled"
            elif job["status"] == "working":
                self._encoder.cancel()

    def clear(self):
        with self._lock:
            self._jobs = [j for j in self._jobs if j["status"] in ("waiting", "working")]

    def reveal(self, job_id):
        out = next((j["out"] for j in self._jobs if j["id"] == job_id), "")
        if out and os.path.exists(out):
            subprocess.Popen(f'"{SYSTEM32.parent / "explorer.exe"}" /select,"{out}"')
            return True
        return False

    def _closing(self):
        self._closed = True
        with self._lock:
            for job in self._jobs:
                if job["status"] == "waiting":
                    job["status"] = "cancelled"
        if self._encoder:
            self._encoder.cancel()
        self._wake.set()


def main():
    api = Api(Config("FrFr Shrink", target=10))

    def ready(window):
        window.dom.document.events.dragover += DOMEventHandler(lambda e: None, True, True, debounce=500)
        window.dom.document.events.drop += DOMEventHandler(api._dropped, True, True)

    start("FrFr Shrink", api, ready)

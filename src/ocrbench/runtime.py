"""Run-time measurement and bookkeeping shared by the v1 pipeline and the legacy v0 runner."""
from __future__ import annotations

import hashlib
import json
import os
import platform
import subprocess
import threading
import time
from pathlib import Path

import cv2
import numpy as np
import psutil


class MemoryMeter:
    """Samples the RSS of this process and its children (e.g. the tesseract subprocess)
    in a background thread. Cross-platform via psutil."""

    def __init__(self, interval: float = 0.01):
        self.proc = psutil.Process()
        self.interval = interval
        self.peak = 0
        self._stop = threading.Event()
        self._t = threading.Thread(target=self._run, daemon=True)

    def _tree_rss(self) -> int:
        total = self.proc.memory_info().rss
        try:
            for ch in self.proc.children(recursive=True):
                try:
                    total += ch.memory_info().rss
                except psutil.Error:
                    pass
        except psutil.Error:
            pass
        return total

    def _run(self):
        while not self._stop.is_set():
            self.peak = max(self.peak, self._tree_rss())
            time.sleep(self.interval)

    def __enter__(self):
        self.peak = self._tree_rss()
        self._t.start()
        return self

    def __exit__(self, *a):
        self._stop.set()
        self._t.join()
        self.peak = max(self.peak, self._tree_rss())

    @property
    def peak_mb(self) -> float:
        return self.peak / 1e6


def child_peak_mb() -> float | None:
    """Largest single child-process RSS (POSIX rusage), cumulative over the process lifetime.
    Catches short-lived subprocesses the sampler can miss. None on Windows."""
    try:
        import resource
        kb = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
        return kb / (1e6 if platform.system() == "Darwin" else 1e3)
    except Exception:  # noqa: BLE001
        return None


def cpu_seconds(proc: psutil.Process | None = None) -> float:
    """User + system CPU time of this process and its exited children."""
    t = (proc or psutil.Process()).cpu_times()
    return float(sum(t[:4]))


def env_info(engine=None) -> dict:
    def sh(cmd):
        try:
            return subprocess.check_output(cmd, cwd=Path(__file__).parent, stderr=subprocess.DEVNULL, text=True).strip()
        except Exception:  # noqa: BLE001
            return None
    return {
        "python": platform.python_version(), "platform": platform.platform(), "machine": platform.machine(),
        "cpu_count": os.cpu_count(), "ram_gb": round(psutil.virtual_memory().total / 1e9, 1),
        "opencv": cv2.__version__, "numpy": np.__version__,
        "engine": getattr(engine, "name", None), "engine_version": engine.version() if engine else None,
        "git_commit": sh(["git", "rev-parse", "HEAD"]), "git_dirty": bool(sh(["git", "status", "--porcelain"])),
        "gpu": "not used / not measured",
    }


def config_hash(cfg: dict) -> str:
    return hashlib.sha256(json.dumps(cfg, sort_keys=True, default=str).encode()).hexdigest()[:12]


def log_heldout(results_root: Path, record: dict) -> int:
    """Append one held-out evaluation to the log. Returns how many were logged before."""
    results_root = Path(results_root)
    results_root.mkdir(parents=True, exist_ok=True)
    log = results_root / "heldout_log.jsonl"
    prior = sum(1 for _ in log.open()) if log.exists() else 0
    with log.open("a") as fh:
        fh.write(json.dumps(record, default=str) + "\n")
    return prior

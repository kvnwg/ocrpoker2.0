"""Evaluation: calibration -> canonical crops -> OCR -> scored metrics.

Recognition (ocr/), calibration (calibration.py), degradation (degrade.py) and quality
(quality.py) are independent modules; this file only orchestrates and scores.
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import subprocess
import threading
import time
from dataclasses import asdict, dataclass
from pathlib import Path

import cv2
import numpy as np
import psutil

from . import calibration as C
from . import degrade as D
from . import fixtures as F
from . import layout as L
from . import quality as Q
from .ocr import PREPROCESSORS, get_engine, levenshtein, normalize

SOURCES = ("simulated", "physical-controlled-fixture", "physical-testing-hub")


@dataclass(frozen=True)
class EvalParams:
    preproc: str = "basic"
    reject_thr: float = 0.5   # confidence below this (or empty output) counts as rejected
    conf_thr: float = 0.8     # accepted + wrong + confidence >= this counts as confident-incorrect


class MemoryMeter:
    """Samples process RSS in a background thread (cross-platform via psutil)."""

    def __init__(self, interval: float = 0.01):
        self.proc = psutil.Process()
        self.interval = interval
        self.peak = 0
        self._stop = threading.Event()
        self._t = threading.Thread(target=self._run, daemon=True)

    def _tree_rss(self) -> int:
        total = self.proc.memory_info().rss
        try:
            for ch in self.proc.children(recursive=True):  # e.g. the tesseract subprocess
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


def _fail_rows(fid_hint, meta, stage, ids=None):
    rows = []
    gt = F.ground_truth(ids) if ids is not None else (F.ground_truth(fid_hint) if fid_hint is not None else {})
    for r in L.SCORED_REGIONS:
        g = gt.get(r.name, "")
        rows.append({**meta, "field": r.name, "kind": r.kind, "group": r.group, "gt": g, "pred": "", "conf": 0.0,
                     "edit": len(g), "exact": False, "missing": True, "rejected": True,
                     "confident_wrong": False, "ocr_ms": 0.0, "stage": stage})
    return rows


def evaluate_frame(frame: np.ndarray, engine, params: EvalParams, meta: dict, hint_fid: int | None = None,
                   with_quality: bool = True) -> tuple[dict, list[dict]]:
    """Returns (frame_row, field_rows)."""
    t0 = time.perf_counter()
    cal = C.calibrate(frame)
    t_cal = time.perf_counter() - t0
    frow = {**meta, "calib_ok": cal.ok, "n_markers": cal.n_markers, "rms_px": cal.rms_px,
            "calib_ms": t_cal * 1e3, "id_ok": False, "record_ok": False, "geometry": cal.metrics,
            "calib_error": cal.error}
    if not cal.ok:
        frow["frame_ms"] = (time.perf_counter() - t0) * 1e3
        frow["stage"] = "calib_fail"
        return frow, _fail_rows(hint_fid, meta, "calib_fail")
    t1 = time.perf_counter()
    canon = C.warp_to_canonical(frame, cal.H)
    frow["warp_ms"] = (time.perf_counter() - t1) * 1e3
    fid = F.decode_id_from_canonical(cv2.cvtColor(canon, cv2.COLOR_BGR2GRAY))
    if fid is None:
        frow["frame_ms"] = (time.perf_counter() - t0) * 1e3
        frow["stage"] = "id_fail"
        return frow, _fail_rows(hint_fid, meta, "id_fail")
    frow["id_ok"] = True
    frow["decoded_fid"] = fid
    if hint_fid is not None and fid != hint_fid:
        frow["id_mismatch"] = True
    gt = F.ground_truth(fid)
    if with_quality:
        frow["quality"] = Q.frame_quality(canon, F.render(fid))
    prep = PREPROCESSORS[params.preproc]
    rows = []
    ocr_total = 0.0
    for r in L.SCORED_REGIONS:
        crop = canon[r.y:r.y + r.h, r.x:r.x + r.w]
        t = time.perf_counter()
        err = None
        try:
            text, conf = engine.recognize(prep(crop), r.kind)
        except Exception as e:  # noqa: BLE001 - recorded as a failure, not swallowed
            text, conf, err = "", 0.0, repr(e)
        ms = (time.perf_counter() - t) * 1e3
        ocr_total += ms
        pred = normalize(r.kind, text)
        g = gt[r.name]
        missing = pred == ""
        exact = pred == g
        rejected = missing or conf < params.reject_thr
        rows.append({**meta, "field": r.name, "kind": r.kind, "group": r.group, "gt": g, "pred": pred,
                     "conf": round(float(conf), 4), "edit": levenshtein(pred, g), "exact": exact,
                     "missing": missing, "rejected": rejected,
                     "confident_wrong": (not exact) and (not missing) and conf >= params.conf_thr,
                     "ocr_ms": ms, "stage": "ocr_error" if err else "ok", **({"error": err} if err else {})})
    frow["ocr_ms_total"] = ocr_total
    frow["frame_ms"] = (time.perf_counter() - t0) * 1e3
    frow["record_ok"] = all(x["exact"] for x in rows)
    frow["stage"] = "ok"
    return frow, rows


def _child_peak_mb() -> float | None:
    """Largest single child-process RSS (POSIX rusage). Catches short-lived subprocesses
    (e.g. tesseract) that the sampler can miss. Cumulative over the process lifetime."""
    try:
        import resource
        kb = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
        return kb / (1e6 if platform.system() == "Darwin" else 1e3)
    except Exception:  # noqa: BLE001 - resource unavailable on Windows
        return None


def _pct(v, q):
    return float(np.percentile(v, q)) if len(v) else float("nan")


def summarize(frames: list[dict], fields: list[dict]) -> dict:
    n = len(fields)
    if n == 0:
        return {}
    gt_len = sum(len(r["gt"]) for r in fields)
    edit = sum(r["edit"] for r in fields)
    acc = [r for r in fields if not r["rejected"]]
    ocr_ms = [r["ocr_ms"] for r in fields if r["stage"] in ("ok", "ocr_error")]
    fms = [f["frame_ms"] for f in frames]
    by_kind = {}
    for kind in sorted({r["kind"] for r in fields}):
        sub = [r for r in fields if r["kind"] == kind]
        by_kind[kind] = {
            "n": len(sub),
            "char_acc": max(0.0, 1 - sum(r["edit"] for r in sub) / max(1, sum(len(r["gt"]) for r in sub))),
            "exact": float(np.mean([r["exact"] for r in sub])),
        }
    # group (seat/pot/board) records
    groups: dict[tuple, list] = {}
    for r in fields:
        groups.setdefault((r["cond"], r["fid"], r["group"]), []).append(r["exact"])
    return {
        "n_frames": len(frames),
        "n_fields": n,
        "char_acc": max(0.0, 1 - edit / max(1, gt_len)),
        "exact_match": float(np.mean([r["exact"] for r in fields])),
        "complete_record": float(np.mean([f["record_ok"] for f in frames])),
        "group_record": float(np.mean([all(v) for v in groups.values()])),
        "missing_rate": float(np.mean([r["missing"] for r in fields])),
        "rejection_rate": float(np.mean([r["rejected"] for r in fields])),
        "accepted_exact": float(np.mean([r["exact"] for r in acc])) if acc else float("nan"),
        "confident_incorrect_rate": float(np.mean([r["confident_wrong"] for r in fields])),
        "calib_fail_rate": float(np.mean([f["stage"] == "calib_fail" for f in frames])),
        "id_fail_rate": float(np.mean([f["stage"] == "id_fail" for f in frames])),
        "ocr_error_rate": float(np.mean([r["stage"] == "ocr_error" for r in fields])),
        "crop_ms": {"p50": _pct(ocr_ms, 50), "p95": _pct(ocr_ms, 95), "p99": _pct(ocr_ms, 99)},
        "frame_ms": {"p50": _pct(fms, 50), "p95": _pct(fms, 95), "p99": _pct(fms, 99)},
        "by_kind": by_kind,
    }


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


def _log_heldout(repo_results: Path, record: dict) -> int:
    log = repo_results / "heldout_log.jsonl"
    prior = sum(1 for _ in log.open()) if log.exists() else 0
    with log.open("a") as fh:
        fh.write(json.dumps(record) + "\n")
    return prior


def run_sim_benchmark(engine_name: str, fids: list[int], conditions: list[tuple[str, D.Degradation]],
                      params: EvalParams, out_dir: Path, results_root: Path) -> dict:
    """SIMULATED benchmark. Output is labelled so and must not be cited as physical accuracy."""
    engine = get_engine(engine_name)
    ok, msg = engine.available()
    if not ok:
        raise RuntimeError(f"{engine_name} unavailable: {msg}")
    splits = sorted({F.split_of(i) for i in fids})
    cfg = {"engine": engine_name, "params": asdict(params), "fids": [fids[0], fids[-1], len(fids)],
           "conditions": [(a, c.to_dict()) for a, c in conditions]}
    meta_run = {"capture_source": "simulated", "splits": splits, "config_hash": config_hash(cfg),
                "params": asdict(params), "started": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    if "heldout" in splits:
        prior = _log_heldout(results_root, {**meta_run, "engine": engine_name, "n_fids": len(fids)})
        meta_run["heldout_prior_looks"] = prior
        if prior:
            print(f"[warn] held-out split has been evaluated {prior} time(s) before; each look is logged.")

    proc = psutil.Process()
    rss0 = proc.memory_info().rss
    t = time.perf_counter()
    engine.load()
    load_s = time.perf_counter() - t
    rss_load = proc.memory_info().rss
    warm = np.full((64, 300, 3), 255, np.uint8)
    for _ in range(3):  # warm-up excluded from timings
        try:
            engine.recognize(warm, "name")
        except Exception:  # noqa: BLE001
            pass

    frames, fields = [], []
    cpu0, wall0 = sum(proc.cpu_times()[:4]), time.perf_counter()  # includes exited child processes
    with MemoryMeter() as mem:
        for ci, (axis, cond) in enumerate(conditions):
            for fid in fids:
                meta = {"fid": fid, "cond": cond.name, "axis": axis, "split": F.split_of(fid)}
                frame = D.apply(F.render(fid), cond, seed=fid * 131 + ci)
                fr, rows = evaluate_frame(frame, engine, params, meta, hint_fid=fid)
                frames.append(fr)
                fields.extend(rows)
    wall = time.perf_counter() - wall0
    cpu = sum(proc.cpu_times()[:4]) - cpu0

    per_cond = {}
    for axis, cond in conditions:
        fr = [f for f in frames if f["cond"] == cond.name]
        fl = [r for r in fields if r["cond"] == cond.name]
        s = summarize(fr, fl)
        s["axis"] = axis
        q = [f["quality"] for f in fr if "quality" in f]
        if q:
            s["quality_mean"] = {k: float(np.nanmean([x[k] for x in q if k in x])) for k in q[0]}
        g = [f["geometry"] for f in fr if f.get("geometry")]
        if g:
            s["geometry_mean"] = {k: float(np.mean([x[k] for x in g])) for k in g[0]}
        per_cond[cond.name] = s
    summary = {
        "run": meta_run, "env": env_info(engine),
        "resources": {"engine_load_s": load_s, "engine_load_rss_delta_mb": (rss_load - rss0) / 1e6,
                      "peak_rss_mb": mem.peak_mb, "peak_child_rss_mb": _child_peak_mb(), "cpu_core_equivalents": cpu / max(wall, 1e-9), "wall_s": wall},
        "overall": summarize(frames, fields), "per_condition": per_cond,
        "disclaimer": "SIMULATED degradations. Not physical-camera or GGPoker accuracy. "
                      "Latency/memory are from this machine, not the target M3.",
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / "fields.jsonl").open("w") as fh:
        for r in fields:
            fh.write(json.dumps(r, default=float) + "\n")
    with (out_dir / "frames.jsonl").open("w") as fh:
        for f in frames:
            f = {k: (None if isinstance(v, np.ndarray) else v) for k, v in f.items()}
            fh.write(json.dumps(f, default=float) + "\n")
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2, default=float))
    return summary

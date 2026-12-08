"""LEGACY v0 physical-session evaluation (superseded by pipeline.py + samples.physical).

Evaluate recorded physical sessions.

controlled-fixture sessions: ground truth comes from the fixture id decoded off the image.
testing-hub sessions: ground truth comes from human annotations (polygon + text per field).
Results are sliced by session, setup folder (distance/yaw/light/...) and EXIF exposure.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import cv2
import numpy as np
import psutil

from . import evaluate as E
from .capture import iter_images, load_image, parse_setup, read_exif
from .dataset import load_splits
from .ocr import PREPROCESSORS, get_engine, levenshtein, normalize


def _rectify(img: np.ndarray, poly: list, pad: int = 2) -> np.ndarray:
    p = np.array(poly, np.float32)
    w = int(round(max(np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[2] - p[3]))))
    h = int(round(max(np.linalg.norm(p[3] - p[0]), np.linalg.norm(p[2] - p[1]))))
    w, h = max(w, 8), max(h, 8)
    M = cv2.getPerspectiveTransform(p, np.array([[0, 0], [w, 0], [w, h], [0, h]], np.float32))
    return cv2.warpPerspective(img, M, (w, h), flags=cv2.INTER_CUBIC)


def _annotated_frame(img, ann, engine, params, meta):
    prep = PREPROCESSORS[params.preproc]
    rows, ill = [], []
    t0 = time.perf_counter()
    for f in ann["fields"]:
        crop = _rectify(img, f["polygon"])
        t = time.perf_counter()
        try:
            text, conf = engine.recognize(prep(crop), f["kind"])
            err = None
        except Exception as e:  # noqa: BLE001
            text, conf, err = "", 0.0, repr(e)
        ms = (time.perf_counter() - t) * 1e3
        pred = normalize(f["kind"], text)
        if not f["legible"]:
            ill.append({"field": f["name"], "pred": pred, "conf": conf, "accepted": bool(pred) and conf >= params.reject_thr})
            continue
        gt = normalize(f["kind"], f["text"])
        exact = pred == gt
        missing = pred == ""
        rows.append({**meta, "field": f["name"], "kind": f["kind"], "group": f.get("group", f["name"]), "gt": gt,
                     "pred": pred, "conf": round(float(conf), 4), "edit": levenshtein(pred, gt), "exact": exact,
                     "missing": missing, "rejected": missing or conf < params.reject_thr,
                     "confident_wrong": (not exact) and (not missing) and conf >= params.conf_thr,
                     "ocr_ms": ms, "stage": "ocr_error" if err else "ok"})
    fr = {**meta, "calib_ok": True, "stage": "ok", "frame_ms": (time.perf_counter() - t0) * 1e3,
          "record_ok": bool(rows) and all(r["exact"] for r in rows), "illegible": ill}
    return fr, rows


def run_session_eval(engine_name: str, session_dir: Path, params: E.EvalParams, out_dir: Path,
                     dataset_root: Path | None = None) -> dict:
    session_dir = Path(session_dir)
    smeta = json.loads((session_dir / "session.json").read_text())
    source = smeta["source"]
    split = None
    if dataset_root:
        for k, ids in load_splits(dataset_root).items():
            if smeta["session_id"] in ids:
                split = k
    engine = get_engine(E.LEGACY_ENGINE_ALIASES.get(engine_name, engine_name))
    ok, msg = engine.available()
    if not ok:
        raise RuntimeError(f"{engine_name} unavailable: {msg}")
    meta_run = {"capture_source": "physical-" + source, "session": smeta["session_id"], "split": split,
                "params": params.__dict__}
    if split == "heldout":
        meta_run["heldout_prior_looks"] = E._log_heldout(Path(dataset_root).parent / "results",
                                                         {**meta_run, "engine": engine_name})
    proc = psutil.Process()
    rss0 = proc.memory_info().rss
    t = time.perf_counter()
    engine.load()
    load_s = time.perf_counter() - t
    rss_load = proc.memory_info().rss

    frames, fields = [], []
    cpu0, wall0 = sum(proc.cpu_times()[:4]), time.perf_counter()
    with E.MemoryMeter() as mem:
        for path in iter_images(session_dir / "images"):
            rel = path.relative_to(session_dir / "images")
            setup = parse_setup(rel.parent.as_posix())
            exif = read_exif(path)
            meta = {"fid": rel.as_posix(), "cond": rel.parent.as_posix() or "root", "axis": "physical",
                    "split": split or "unassigned", "setup": setup,
                    "exposure_time": exif.get("ExposureTime"), "iso": exif.get("ISOSpeedRatings") or exif.get("PhotographicSensitivity")}
            img = load_image(path)
            ann_path = session_dir / "annotations" / (path.stem + ".json")
            if source == "testing-hub":
                if not ann_path.exists():
                    continue  # unannotated frames cannot be scored
                fr, rows = _annotated_frame(img, json.loads(ann_path.read_text()), engine, params, meta)
            else:
                fr, rows = E.evaluate_frame(img, engine, params, meta, hint_fid=None)
            frames.append(fr)
            fields.extend(rows)
    wall = time.perf_counter() - wall0
    cpu = sum(proc.cpu_times()[:4]) - cpu0

    per_cond = {}
    for cond in sorted({f["cond"] for f in frames}):
        fr = [f for f in frames if f["cond"] == cond]
        fl = [r for r in fields if r["cond"] == cond]
        per_cond[cond] = E.summarize(fr, fl)
        q = [f["quality"] for f in fr if "quality" in f]
        if q:
            per_cond[cond]["quality_mean"] = {k: float(np.nanmean([x[k] for x in q if k in x])) for k in q[0]}
        g = [f["geometry"] for f in fr if f.get("geometry")]
        if g:
            per_cond[cond]["geometry_mean"] = {k: float(np.mean([x[k] for x in g])) for k in g[0]}
    ill = [i for f in frames for i in f.get("illegible", [])]
    summary = {
        "run": meta_run, "env": E.env_info(engine),
        "resources": {"engine_load_s": load_s, "engine_load_rss_delta_mb": (rss_load - rss0) / 1e6,
                      "peak_rss_mb": mem.peak_mb, "cpu_core_equivalents": cpu / max(wall, 1e-9), "wall_s": wall},
        "overall": E.summarize(frames, fields), "per_condition": per_cond,
        "illegible_fields": {"n": len(ill), "accepted_rate": float(np.mean([i["accepted"] for i in ill])) if ill else None},
        "disclaimer": f"Physical-camera results for source '{source}'. Not transferable to other displays, "
                      "cameras or interfaces without separate validation.",
    }
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "fields.jsonl").write_text("\n".join(json.dumps(r, default=float) for r in fields))
    (out_dir / "frames.jsonl").write_text("\n".join(json.dumps(f, default=float) for f in frames))
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2, default=float))
    return summary

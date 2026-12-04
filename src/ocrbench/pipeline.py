"""v1 runner (ADR-001 M2): staged pipeline over Samples with oracle injection.

Modes per sample:
  pipeline         every stage real: localizer, id decode, crops from the camera frame
  oracle_geometry  true homography and true fixture id (simulated samples only)
  reference        crops from the clean digital fixture, no camera: the recognizer ceiling
Error budget (metrics.error_budget): camera loss = reference - oracle_geometry, localization and
identification loss = oracle_geometry - pipeline. Physical samples have no oracle geometry, so
their budget is reference vs pipeline until a marker-free localizer is scored against ArUco (M3).

Outputs a v1 run (store.py). No metric is computed here; metrics.py reads the stored predictions.
"""
from __future__ import annotations

import time
from dataclasses import asdict, dataclass
from pathlib import Path

import psutil

from . import fixtures as F
from . import grammar as G
from . import layout as L
from . import quality as Q
from . import store
from .ocr import PREPROCESSORS
from .runtime import MemoryMeter, child_peak_mb, config_hash, cpu_seconds, env_info, log_heldout
from .samples import Sample
from .stages import LOCALIZERS, Recognizer, corner_error_canon_px, extract, identify, oracle_geometry, warp

REPO = Path(__file__).resolve().parents[2]

DISCLAIMER = {
    "simulated": "SIMULATED camera degradations. Not physical-camera accuracy and not GGPoker accuracy. "
                 "Latency and memory are for the machine in env, not the target M3.",
    "physical-controlled-fixture": "Physical iPhone photos of controlled display fixtures. Not GGPoker accuracy; "
                                   "valid only for the displays, cameras and setups recorded in this run.",
    "physical-testing-hub": "Physical photos of the GGPoker Testing Hub under RA-2026-001. Offline evaluation only.",
}


@dataclass(frozen=True)
class PipelineConfig:
    engine: str = "tesseract"
    route: tuple = ()                 # ((kind, engine), ...) overrides the engine for listed kinds
    enhance: str = "basic"
    grammar: str = "fixture-v1"
    localizer: str = "aruco"
    modes: tuple = ("pipeline",)

    def to_dict(self) -> dict:
        d = asdict(self)
        d["route"] = dict(self.route) or None
        d["modes"] = list(self.modes)
        return d


def _ms(t0: float) -> float:
    return (time.perf_counter() - t0) * 1e3


def _base(s: Sample, mode: str) -> dict:
    return {"frame_id": s.frame_id, "mode": mode, "source": s.source, "split": s.split, "condition": s.condition,
            "axis": s.axis, "setup": s.setup, "session_id": s.session_id}


def _fail_rows(s: Sample, base: dict, family: str | None, stage: str, recog: Recognizer) -> list:
    """Known ground truth + failure before recognition: every field counts as missing.
    Unknown ground truth (physical, unidentified): no rows; the frame is still reported."""
    if s.true_fid is None or family is None:
        return []
    gt = F.ground_truth(s.true_fid, family)
    return [{**base, "fixture_id": s.true_fid, "family": family, "field": r.name, "kind": r.kind, "group": r.group,
             "gt": gt[r.name], "legible": True, "raw": None, "pred": "", "valid": None, "conf": 0.0,
             "engine": recog.engine_for(r.kind), "stage": stage, "error": None, "ms": {}, "cached": False}
            for r in L.scored_regions(family)]


def _recognize_fields(base: dict, canon, gt_fid: int, fixture_id: int, family: str, recog: Recognizer,
                      enhance, grammar) -> tuple[list, float, float]:
    gt = F.ground_truth(gt_fid, family)
    rows, enh_total, rec_total = [], 0.0, 0.0
    for r in L.scored_regions(family):
        crop = extract(canon, r)
        t = time.perf_counter()
        img = enhance(crop)
        e_ms = _ms(t)
        err = None
        try:
            raw, conf, eng, r_ms = recog(img, r.kind)
        except Exception as e:  # noqa: BLE001 - recorded as a field failure, not swallowed
            raw, conf, eng, r_ms, err = "", 0.0, recog.engine_for(r.kind), 0.0, repr(e)
        pred, valid = grammar.decode(r.kind, raw)
        enh_total += e_ms
        rec_total += r_ms
        rows.append({**base, "fixture_id": fixture_id, "family": family, "field": r.name, "kind": r.kind,
                     "group": r.group, "gt": gt[r.name], "legible": True, "raw": raw, "pred": pred, "valid": valid,
                     "conf": conf, "engine": eng, "stage": "ocr_error" if err else "ok", "error": err,
                     "ms": {"enhance": e_ms, "recognize": r_ms}, "cached": False})
    return rows, enh_total, rec_total


def _geometric(s: Sample, image, oracle_H, mode: str, localize, recog, enhance, grammar):
    """pipeline / oracle_geometry modes. Returns (frame_row, pred_rows, fid, family)."""
    base = _base(s, mode)
    t0 = time.perf_counter()
    geom = localize(image) if mode == "pipeline" else oracle_geometry(oracle_H, s.family)
    ms = {"localize": _ms(t0)}
    family = s.family or geom.family
    fr = {**base, "fixture_id": s.true_fid, "family": family, "stage": "ok", "localize": geom.record(),
          "identify": {"ok": False, "decoded": None, "oracle": mode == "oracle_geometry"}, "quality": None, "ms": ms}
    if mode == "pipeline" and oracle_H is not None and geom.ok:
        fr["localize"]["corner_err_canon_px"] = corner_error_canon_px(geom.H, oracle_H)
    if not geom.ok:
        fr["stage"] = "localize_fail"
        ms["frame"] = _ms(t0)
        return fr, _fail_rows(s, base, family, "localize_fail", recog), None, family
    t = time.perf_counter()
    canon = warp(image, geom)
    ms["warp"] = _ms(t)
    if mode == "oracle_geometry":
        fid = s.true_fid
        fr["identify"].update(ok=True, decoded=fid)
    else:
        t = time.perf_counter()
        decoded = identify(canon)
        ms["identify"] = _ms(t)
        fr["identify"].update(ok=decoded is not None, decoded=decoded)
        if decoded is None:
            fr["stage"] = "id_fail"
            ms["frame"] = _ms(t0)
            return fr, _fail_rows(s, base, family, "id_fail", recog), None, family
        if s.true_fid is not None and decoded != s.true_fid:
            fr["identify"]["mismatch"] = True
        fid = decoded
    gt_fid = s.true_fid if s.true_fid is not None else fid
    if fr["fixture_id"] is None:
        fr["fixture_id"] = fid
    if mode == "pipeline":
        fr["quality"] = Q.frame_quality(canon, F.render(gt_fid, family), family,
                                        (geom.metrics or {}).get("px_per_canvas_px"))
    rows, e_ms, r_ms = _recognize_fields(base, canon, gt_fid, fr["fixture_id"], family, recog, enhance, grammar)
    ms.update(enhance=e_ms, recognize=r_ms, frame=_ms(t0))
    return fr, rows, fid, family


def _reference(s: Sample, fid: int, family: str, recog, enhance, grammar, cache: dict):
    """Clean digital crops of the same fixture. Engines are deterministic, so each fixture is
    recognised once and reused for every frame that shows it (later copies marked cached)."""
    base = _base(s, "reference")
    key = (family, fid)
    cached = key in cache
    if not cached:
        rows, e_ms, r_ms = _recognize_fields({}, F.render(fid, family), fid, fid, family, recog, enhance, grammar)
        cache[key] = (rows, e_ms + r_ms)
    rows, total = cache[key]
    out = [{**r, **base, "cached": cached} for r in rows]
    fr = {**base, "fixture_id": fid, "family": family, "stage": "ok",
          "localize": {"method": "reference", "ok": True, "family": family, "geometry": {}},
          "identify": {"ok": True, "decoded": fid, "oracle": True}, "quality": None,
          "ms": {"frame": None if cached else total}}
    return fr, out


def run(samples: list, cfg: PipelineConfig, out_dir, label: str | None = None, results_root=None,
        progress: bool = False) -> store.Run:
    if not samples:
        raise ValueError("no samples")
    sources = {s.source for s in samples}
    if len(sources) != 1:
        raise ValueError(f"one capture source per run, got {sorted(sources)}")
    source = sources.pop()
    bad = set(cfg.modes) - set(store.MODES)
    if bad:
        raise ValueError(f"unknown modes {sorted(bad)}")
    recog = Recognizer(cfg.engine, dict(cfg.route))
    recog.check()
    grammar = G.get(cfg.grammar)
    enhance = PREPROCESSORS[cfg.enhance]
    localize = LOCALIZERS[cfg.localizer]()
    splits = sorted({s.split for s in samples})
    manifest = {
        "label": label or Path(out_dir).name, "source": source, "created": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "pipeline": cfg.to_dict(),
        "config_hash": config_hash({"pipeline": cfg.to_dict(), "samples": [s.frame_id for s in samples]}),
        "policy": {"reject_thr": 0.5, "conf_thr": 0.8},
        "samples": {"n": len(samples), "splits": splits,
                    "sessions": sorted({s.session_id for s in samples if s.session_id}),
                    "families": sorted({s.family for s in samples if s.family}),
                    "conditions": list(dict.fromkeys(s.condition for s in samples))},
        "disclaimer": DISCLAIMER[source],
    }
    if "heldout" in splits:
        manifest["heldout_prior_looks"] = log_heldout(Path(results_root) if results_root else REPO / "results",
                                                      {"label": manifest["label"], "source": source,
                                                       "pipeline": cfg.to_dict(), "n": len(samples),
                                                       "time": manifest["created"]})
        if manifest["heldout_prior_looks"]:
            print(f"[warn] held-out data evaluated {manifest['heldout_prior_looks']} time(s) before; logged.")
    proc = psutil.Process()
    recog.load(proc)
    manifest["engines"] = recog.load_stats
    frames, preds, ref_cache = [], [], {}
    cpu0, wall0 = cpu_seconds(proc), time.perf_counter()
    with MemoryMeter() as mem:
        for i, s in enumerate(samples):
            image, oracle_H = s.loader()
            fid_seen, family_seen = None, s.family
            for mode in cfg.modes:
                if mode == "reference" or (mode == "oracle_geometry" and (oracle_H is None or s.true_fid is None)):
                    continue
                fr, rows, fid, fam = _geometric(s, image, oracle_H, mode, localize, recog, enhance, grammar)
                frames.append(fr)
                preds.extend(rows)
                if mode == "pipeline":
                    fid_seen, family_seen = fid, fam or family_seen
            if "reference" in cfg.modes:
                fid = s.true_fid if s.true_fid is not None else fid_seen
                if fid is not None and family_seen is not None:
                    fr, rows = _reference(s, fid, family_seen, recog, enhance, grammar, ref_cache)
                    frames.append(fr)
                    preds.extend(rows)
            if progress and (i + 1) % 50 == 0:
                print(f"[{time.strftime('%H:%M:%S')}] {i + 1}/{len(samples)} samples", flush=True)
    wall = time.perf_counter() - wall0
    manifest["resources"] = {"peak_rss_mb": mem.peak_mb, "peak_child_rss_mb": child_peak_mb(),
                             "cpu_core_equivalents": (cpu_seconds(proc) - cpu0) / max(wall, 1e-9), "wall_s": wall,
                             "gpu": "not used / not measured"}
    manifest["env"] = env_info()
    store.write_run(out_dir, manifest, frames, preds)
    return store.load_run(out_dir)

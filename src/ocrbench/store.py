"""Run storage (ADR-001 M1). Stored predictions are the source of truth; metrics are pure
functions over them (metrics.py), so they can be recomputed without rerunning inference.

Format v1, one directory per run:
  manifest.json      schema_version, label, source, pipeline config, engines, env, resources,
                     default policy, sample summary, disclaimer
  frames.jsonl       one row per (frame, mode)
  predictions.jsonl  one row per (frame, mode, field), including the raw engine text, so a new
                     decode grammar can be applied without OCR (see redecode)

v0 runs (summary.json + frames.jsonl + fields.jsonl from the legacy runner) are read through an
adapter and never rewritten, so the frozen goldens stay byte-identical.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

SCHEMA_VERSION = 1
SOURCES = ("simulated", "physical-controlled-fixture", "physical-testing-hub")
MODES = ("pipeline", "oracle_geometry", "reference")
FAIL_STAGES = ("localize_fail", "id_fail")
# v0 Tesseract always ran with per-kind character whitelists; v1 names that variant explicitly.
V0_ENGINE_VARIANT = {"tesseract": "tesseract+wl"}


@dataclass
class Run:
    path: Path | None
    manifest: dict
    frames: list
    preds: list

    @property
    def schema(self) -> int:
        return int(self.manifest.get("schema_version", 0))

    @property
    def source(self) -> str:
        return self.manifest["source"]

    @property
    def label(self) -> str:
        return self.manifest.get("label") or (self.path.name if self.path else "run")

    def modes(self) -> list:
        seen: list = []
        for f in self.frames:
            if f["mode"] not in seen:
                seen.append(f["mode"])
        return seen

    def select(self, mode: str) -> tuple[list, list]:
        return ([f for f in self.frames if f["mode"] == mode], [p for p in self.preds if p["mode"] == mode])


def _default(o):
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, Path):
        return str(o)
    raise TypeError(f"not JSON serialisable: {type(o).__name__}")


def _read_jsonl(path: Path) -> list:
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def write_run(out_dir, manifest: dict, frames: list, preds: list) -> Path:
    out = Path(out_dir)
    if manifest.get("source") not in SOURCES:
        raise ValueError(f"manifest.source must be one of {SOURCES}")
    bad = {f["mode"] for f in frames} - set(MODES)
    if bad:
        raise ValueError(f"unknown modes: {sorted(bad)}")
    out.mkdir(parents=True, exist_ok=True)
    m = {**manifest, "schema_version": SCHEMA_VERSION}
    for name in ("manifest.json", "frames.jsonl", "predictions.jsonl", "summary.json", "fields.jsonl"):
        if (out / name).exists():
            raise FileExistsError(f"Existing run data in {out}. Choose a new output directory.")
    with (out / "manifest.json").open("x") as fh:
        json.dump(m, fh, indent=2, default=_default)
    for name, rows in (("frames.jsonl", frames), ("predictions.jsonl", preds)):
        with (out / name).open("x") as fh:
            for r in rows:
                fh.write(json.dumps(r, default=_default) + "\n")
    return out


def load_run(run_dir) -> Run:
    d = Path(run_dir)
    if (d / "manifest.json").exists():
        m = json.loads((d / "manifest.json").read_text())
        if m.get("schema_version") != SCHEMA_VERSION:
            raise ValueError(f"{d}: unsupported schema_version {m.get('schema_version')}")
        return Run(d, m, _read_jsonl(d / "frames.jsonl"), _read_jsonl(d / "predictions.jsonl"))
    if (d / "summary.json").exists() and (d / "fields.jsonl").exists():
        return _adapt_v0(d)
    raise FileNotFoundError(f"no run found in {d}")


def redecode(run: Run, grammar_name: str, out_dir) -> Path:
    """Apply another decode grammar to the stored raw engine text. No inference."""
    from .grammar import get as get_grammar
    if run.schema < 1:
        raise ValueError("v0 runs did not store raw engine text; rerun with the v1 pipeline")
    g = get_grammar(grammar_name)
    preds = []
    for p in run.preds:
        q = dict(p)
        if p.get("raw") is not None:
            q["pred"], q["valid"] = g.decode(p["kind"], p["raw"])
        preds.append(q)
    m = {**run.manifest, "label": f"{run.label}+{grammar_name}",
         "derived_from": {"run": run.label, "op": f"redecode:{grammar_name}"},
         "pipeline": {**run.manifest.get("pipeline", {}), "grammar": grammar_name}}
    return write_run(out_dir, m, run.frames, preds)


# ---------------- v0 adapter ----------------

def _v0_frame_id(r: dict) -> str:
    return f"{r.get('cond', 'root')}/{r['fid']}"


def _v0_stage(stage):
    return "localize_fail" if stage == "calib_fail" else stage


def _adapt_v0(d: Path) -> Run:
    summary = json.loads((d / "summary.json").read_text())
    run, env = summary["run"], summary["env"]
    params = run["params"]
    source = run["capture_source"]
    engine = V0_ENGINE_VARIANT.get(env.get("engine"), env.get("engine"))
    manifest = {
        "schema_version": 0, "label": d.name, "source": source,
        "pipeline": {"engine": engine, "route": None, "enhance": params["preproc"], "grammar": "v0",
                     "localizer": "aruco", "modes": ["pipeline"]},
        "policy": {"reject_thr": params["reject_thr"], "conf_thr": params["conf_thr"]},
        "env": env, "resources": summary.get("resources", {}), "legacy_run": run,
        "disclaimer": summary.get("disclaimer", ""),
    }
    frames, fixture_of = [], {}
    for f in _read_jsonl(d / "frames.jsonl"):
        fid = f["fid"] if isinstance(f.get("fid"), int) else f.get("decoded_fid")
        frame_id = _v0_frame_id(f)
        fixture_of[frame_id] = fid
        frames.append({
            "frame_id": frame_id, "mode": "pipeline", "fixture_id": fid, "family": "table",
            "session_id": run.get("session"), "source": source, "split": f.get("split"),
            "condition": f.get("cond"), "axis": f.get("axis"), "setup": f.get("setup") or {},
            "stage": _v0_stage(f.get("stage")),
            "localize": {"method": "aruco", "ok": f.get("calib_ok"), "n_markers": f.get("n_markers"),
                         "rms_px": f.get("rms_px"), "error": f.get("calib_error"),
                         "geometry": f.get("geometry") or {}},
            "identify": {"ok": f.get("id_ok"), "decoded": f.get("decoded_fid")},
            "quality": f.get("quality"),
            "ms": {"localize": f.get("calib_ms"), "warp": f.get("warp_ms"), "recognize": f.get("ocr_ms_total"),
                   "frame": f.get("frame_ms")},
            "legacy": {"record_ok": f.get("record_ok")},
        })
    preds = []
    for r in _read_jsonl(d / "fields.jsonl"):
        stage = _v0_stage(r.get("stage"))
        frame_id = _v0_frame_id(r)
        unknown_gt = r.get("gt", "") == "" and stage in FAIL_STAGES
        preds.append({
            "frame_id": frame_id, "mode": "pipeline", "fixture_id": fixture_of.get(frame_id), "family": "table",
            "source": source, "split": r.get("split"), "condition": r.get("cond"), "axis": r.get("axis"),
            "setup": r.get("setup") or {}, "field": r["field"], "kind": r["kind"], "group": r["group"],
            "gt": None if unknown_gt else r["gt"], "legible": True, "raw": None, "pred": r.get("pred", ""),
            "valid": None, "conf": r.get("conf", 0.0), "engine": engine, "stage": stage, "error": r.get("error"),
            "ms": {"recognize": r.get("ocr_ms")}, "cached": False,
            "legacy": {k: r.get(k) for k in ("edit", "exact", "missing", "rejected", "confident_wrong")},
        })
    return Run(d, manifest, frames, preds)


def _name_key(s: str) -> str:
    return "".join(ch for ch in s.lower() if ch.isalnum())


def snap_to_roster(pred: str, roster: list, max_dist: int = 2) -> str:
    """Nearest roster name if it is unique and within max_dist edits (case, '_' and '-' ignored); else pred."""
    from .ocr.base import levenshtein
    if not pred or not roster:
        return pred
    k = _name_key(pred)
    d = sorted((levenshtein(k, _name_key(n)), n) for n in roster)
    if d[0][0] <= max_dist and (len(d) == 1 or d[1][0] > d[0][0]):
        return d[0][1]
    return pred


def lexicon_snap(run: Run, out_dir, max_dist: int = 2) -> Path:
    """Named hint variant (E034): snap name reads to the table roster. The roster stands in for an
    independent seat list (on the Testing Hub: the hand-history export), so this is a '+lex' variant,
    never the fair baseline. For fixtures the roster is the fixture's own name list. No inference."""
    from . import fixtures as F
    frames = {(f["frame_id"], f["mode"]): f for f in run.frames}
    rosters: dict = {}
    preds = []
    for p in run.preds:
        q = dict(p)
        f = frames.get((p["frame_id"], p.get("mode", "pipeline")))
        fid = (f or {}).get("fixture_id")
        if p["kind"] == "name" and fid is not None and q.get("pred"):
            fam = f.get("family") or "table"
            if (fam, fid) not in rosters:
                gt = F.ground_truth(fid, fam)
                rosters[(fam, fid)] = sorted({v for k_, v in gt.items() if k_.endswith("_name")})
            q["pred"] = snap_to_roster(q["pred"], rosters[(fam, fid)], max_dist)
        preds.append(q)
    m = {**run.manifest, "label": f"{run.label}+lex",
         "derived_from": {"run": run.label, "op": f"lexicon_snap:max_dist={max_dist}"}}
    return write_run(out_dir, m, run.frames, preds)

"""Samples: what the v1 pipeline evaluates. One data model for simulated and physical frames.

A Sample carries a lazy loader returning (image, oracle_H) where oracle_H is the true
image -> canonical homography, known only for simulated frames.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import numpy as np

from . import degrade as D
from . import fixtures as F
from .capture import iter_images, load_image, parse_setup, read_exif
from .dataset import load_splits


@dataclass
class Sample:
    frame_id: str
    source: str
    split: str
    loader: Callable[[], tuple]          # () -> (image BGR, oracle_H or None)
    condition: str = "root"
    axis: str = ""
    setup: dict = field(default_factory=dict)
    session_id: str | None = None
    true_fid: int | None = None          # known for simulated frames
    family: str | None = None            # known for simulated frames; None = detect from markers
    meta: dict = field(default_factory=dict)


_ALL_NAMES = [c.name for _, c in D.all_conditions()]


def condition_seed(fid: int, cond_name: str, local_index: int = 0) -> int:
    """v0 seeding (fid * 131 + condition index in the full sweep list), so any subset of
    conditions renders exactly the frames the full sweep renders."""
    ci = _ALL_NAMES.index(cond_name) if cond_name in _ALL_NAMES else 1000 + local_index
    return fid * 131 + ci


def simulated(fids: list, conditions: list, family: str = "table") -> list:
    out = []
    for local_i, (axis, cond) in enumerate(conditions):
        for fid in fids:
            seed = condition_seed(fid, cond.name, local_i)

            def load(fid=fid, cond=cond, seed=seed, family=family):
                frame, H = D.apply_with_geometry(F.render(fid, family), cond, seed=seed)
                return frame, np.linalg.inv(H)

            frame_id = f"{cond.name}/{fid}" if family == "table" else f"{cond.name}/{family}-{fid}"
            out.append(Sample(frame_id=frame_id, source="simulated", split=F.split_of(fid), loader=load,
                              condition=cond.name, axis=axis, true_fid=fid, family=family,
                              meta={"seed": seed, "degradation": cond.to_dict()}))
    return out


def _session_split(dataset_root, session_id: str) -> str | None:
    if dataset_root is None:
        return None
    for split, ids in load_splits(Path(dataset_root)).items():
        if session_id in ids:
            return split
    return None


def physical(session_dir, dataset_root=None, skip_top_level=False) -> list:
    """Photos of a controlled-fixture session. Fixture id and family are decoded from each photo.

    skip_top_level drops images directly in images/ (not in a block folder) and any image whose
    file stem starts with "rig" (the setup photo of the whole rig)."""
    sdir = Path(session_dir)
    meta = json.loads((sdir / "session.json").read_text())
    if meta.get("source") != "controlled-fixture":
        raise ValueError("the v1 pipeline evaluates controlled-fixture sessions; Testing Hub sessions need "
                         "layout profiles (ADR-001 M7) and still use the legacy eval-session path")
    split = _session_split(dataset_root, meta["session_id"]) or "unassigned"
    out = []
    for path in iter_images(sdir / "images"):
        rel = path.relative_to(sdir / "images")
        if skip_top_level and (rel.parent.as_posix() == "." or path.stem.lower().startswith("rig")):
            continue
        cond = rel.parent.as_posix() if rel.parent.as_posix() != "." else "root"   # "/" on every OS (E024)

        def load(path=path):
            return load_image(path), None

        out.append(Sample(frame_id=rel.as_posix(), source="physical-controlled-fixture", split=split, loader=load,
                          condition=cond, axis="physical", setup=parse_setup(cond), session_id=meta["session_id"],
                          meta={"exif": read_exif(path)}))
    return out

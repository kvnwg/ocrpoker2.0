"""Card ranks by template matching instead of OCR (RESEARCH_LOG E033).

A card rank is a fixed image drawn by the interface, so it can be classified by comparing the camera crop
with clean renders of every rank, instead of being read as text. Templates come from the interface's own
renderer (for the fixtures: fixtures.render); no camera data, no training. The crop arrives enhanced the same
way as for OCR (prep_basic: dark glyph on light). Abstains when the best match is weak or not clearly ahead.
Only for kind 'rank'; route it per kind, e.g. `rank=rank-template`."""
from __future__ import annotations

import cv2
import numpy as np

from .base import OCREngine, prep_basic

SIZE = (56, 56)          # template (w, h) after resizing the whole rank region
PAD = 4                  # the camera crop is resized to SIZE + 2*PAD so the template can shift a little
MIN_SCORE = 0.55
MIN_MARGIN = 0.06


def _norm(img: np.ndarray, size) -> np.ndarray:
    g = img if img.ndim == 2 else cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return cv2.resize(g, size, interpolation=cv2.INTER_AREA).astype(np.float32)


def fixture_templates(n_fixtures: int = 120) -> dict:
    """rank -> list of templates, rendered from fixture tables (both themes occur among the ids)."""
    from .. import fixtures as F, layout as L, stages as S
    out: dict = {}
    for fid in range(n_fixtures):
        canon = F.render(fid, "table")
        gt = F.ground_truth(fid, "table")
        for r in L.scored_regions("table"):
            if r.kind != "rank":
                continue
            t = _norm(prep_basic(S.extract(canon, r)), SIZE)
            bucket = out.setdefault(gt[r.name], [])
            if not any(np.abs(t - u).mean() < 2.0 for u in bucket):   # keep distinct renders only
                bucket.append(t)
    return out


def classify(crop: np.ndarray, templates: dict) -> tuple[str, float, float]:
    """(rank, best score, margin to the best other rank)."""
    x = _norm(crop, (SIZE[0] + 2 * PAD, SIZE[1] + 2 * PAD))
    best: dict = {}
    for rank, ts in templates.items():
        best[rank] = max(float(cv2.matchTemplate(x, t, cv2.TM_CCOEFF_NORMED).max()) for t in ts)
    ranked = sorted(best.items(), key=lambda kv: -kv[1])
    (r1, s1), (_, s2) = ranked[0], ranked[1]
    return r1, s1, s1 - s2


class RankTemplateEngine(OCREngine):
    name = "rank-template"

    def __init__(self):
        self.templates = None

    def available(self) -> tuple[bool, str]:
        return True, ""

    def load(self) -> None:
        self.templates = fixture_templates()

    def version(self) -> str:
        n = sum(len(v) for v in (self.templates or {}).values())
        return f"rank-template fixtures ({n} templates)"

    def recognize(self, crop_bgr: np.ndarray, kind: str) -> tuple[str, float]:
        if kind != "rank":
            return "", 0.0
        if self.templates is None:
            self.load()
        rank, score, margin = classify(crop_bgr, self.templates)
        if score < MIN_SCORE or margin < MIN_MARGIN:
            return "", 0.0
        return rank, float(min(1.0, score) * min(1.0, margin / (2 * MIN_MARGIN)))

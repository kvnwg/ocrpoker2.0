"""Concrete engine adapters. Heavy imports are lazy so missing engines never break the harness."""
from __future__ import annotations

import os
import shutil

import cv2
import numpy as np

from .base import OCREngine

_WL = {
    "name": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_",
    "amount": "0123456789,",
    "rank": "A2345678910JQK",
}


class TesseractEngine(OCREngine):
    """Plain Tesseract LSTM, single text line, no engine-specific hints (the fair baseline)."""
    name = "tesseract"
    use_whitelist = False

    def available(self):
        cmd = os.environ.get("TESSERACT_CMD") or shutil.which("tesseract")
        try:
            import pytesseract  # noqa: F401
        except ImportError:
            return False, "pytesseract not installed"
        if not cmd:
            return False, "tesseract binary not found (set TESSERACT_CMD)"
        if not os.path.isfile(cmd) and not shutil.which(cmd):
            return False, f"TESSERACT_CMD points to a missing file: {cmd}"
        return True, ""

    def load(self):
        import pytesseract
        if os.environ.get("TESSERACT_CMD"):
            pytesseract.pytesseract.tesseract_cmd = os.environ["TESSERACT_CMD"]

    def version(self):
        import pytesseract
        return str(pytesseract.get_tesseract_version())

    def recognize(self, crop_bgr, kind):
        import pytesseract
        cfg = "--oem 1 --psm 7"
        if self.use_whitelist:
            cfg += f" -c tessedit_char_whitelist={_WL.get(kind, _WL['name'])}"
        d = pytesseract.image_to_data(crop_bgr, config=cfg, output_type=pytesseract.Output.DICT)
        words, confs = [], []
        for t, c in zip(d["text"], d["conf"]):
            if t.strip() and float(c) >= 0:
                words.append(t.strip())
                confs.append(float(c) / 100.0)
        if not words:
            return "", 0.0
        return "".join(words), float(np.mean(confs))


class TesseractWLEngine(TesseractEngine):
    """Tesseract with per-kind character whitelists (the v0 behaviour). An engine-specific hint,
    so it is reported as its own variant, never as the default comparison."""
    name = "tesseract+wl"
    use_whitelist = True


class RapidOCREngine(OCREngine):
    """RapidOCR (ONNX). Two adapter modes, benchmarked separately on purpose:
    - full: detection + recognition (default pipeline, meant for whole images)
    - rec-only: recognition on a pre-cropped single line (matches our fixed-region crops)
    Internal score filtering is disabled (text_score=0) so the harness applies one shared
    rejection policy to every engine.
    """
    name = "rapidocr"
    rec_only = False

    def available(self):
        try:
            import rapidocr_onnxruntime  # noqa: F401
            return True, ""
        except ImportError:
            return False, "rapidocr-onnxruntime not installed"

    def load(self):
        from rapidocr_onnxruntime import RapidOCR
        kw = {"text_score": 0.0}
        if self.rec_only:
            kw.update(use_text_det=False, use_angle_cls=False)
        self._ocr = RapidOCR(**kw)

    def version(self):
        try:
            from importlib.metadata import version
            return version("rapidocr-onnxruntime")
        except Exception:
            return "unknown"

    def recognize(self, crop_bgr, kind):
        res, _ = self._ocr(crop_bgr)
        if not res:
            return "", 0.0
        texts = [r[1] for r in res]
        confs = [float(r[2]) for r in res]
        return "".join(texts), float(np.mean(confs))


class RapidOCRRecEngine(RapidOCREngine):
    name = "rapidocr-rec"
    rec_only = True


class PaddleOCREngine(OCREngine):
    name = "paddleocr"

    def available(self):
        try:
            import paddleocr  # noqa: F401
            return True, ""
        except ImportError:
            return False, "paddleocr/paddlepaddle not installed"

    def load(self):
        from paddleocr import PaddleOCR
        self._ocr = PaddleOCR(use_angle_cls=False, lang="en", show_log=False)

    def version(self):
        try:
            from importlib.metadata import version
            return version("paddleocr")
        except Exception:
            return "unknown"

    def recognize(self, crop_bgr, kind):
        res = self._ocr.ocr(crop_bgr, cls=False)
        lines = res[0] if res and res[0] else []
        if not lines:
            return "", 0.0
        return "".join(l[1][0] for l in lines), float(np.mean([l[1][1] for l in lines]))


class AppleVisionEngine(OCREngine):
    """macOS only (pyobjc-framework-Vision). First run on the Mac 2026-12-04 (RESEARCH_LOG E020)."""
    name = "applevision"

    def available(self):
        try:
            import Vision  # noqa: F401
            return True, ""
        except ImportError:
            return False, "needs macOS with pyobjc-framework-Vision"

    def version(self):
        import platform
        return f"macOS {platform.mac_ver()[0]}"

    def recognize(self, crop_bgr, kind):
        import contextlib

        import Vision
        from Foundation import NSData
        try:  # fresh autorelease pool per crop, so memory does not grow over long runs
            import objc
            pool = objc.autorelease_pool()
        except Exception:  # noqa: BLE001
            pool = contextlib.nullcontext()
        with pool:
            ok, png = cv2.imencode(".png", crop_bgr)
            if not ok:
                return "", 0.0
            buf = png.tobytes()
            data = NSData.dataWithBytes_length_(buf, len(buf))
            req = None
            for attempt in range(2):   # E020: Vision can fail silently mid-run; retry once, then raise
                handler = Vision.VNImageRequestHandler.alloc().initWithData_options_(data, None)
                req = Vision.VNRecognizeTextRequest.alloc().init()
                req.setRecognitionLevel_(Vision.VNRequestTextRecognitionLevelAccurate)
                req.setUsesLanguageCorrection_(False)
                res = handler.performRequests_error_([req], None)
                ok_, err = res if isinstance(res, tuple) else (res, None)
                if ok_ and err is None:
                    break
            else:
                raise RuntimeError(f"Vision performRequests failed: {err}")
            found = []
            for obs in req.results() or []:
                cands = obs.topCandidates_(1)
                if not cands:
                    continue
                cand = cands[0]
                found.append((float(obs.boundingBox().origin.x), str(cand.string()), float(cand.confidence())))
        if not found:
            return "", 0.0
        found.sort(key=lambda t: t[0])   # left to right; Vision does not guarantee order
        return "".join(t[1] for t in found), float(np.mean([t[2] for t in found]))

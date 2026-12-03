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
    name = "tesseract"

    def available(self):
        cmd = os.environ.get("TESSERACT_CMD") or shutil.which("tesseract")
        try:
            import pytesseract  # noqa: F401
        except ImportError:
            return False, "pytesseract not installed"
        return (True, "") if cmd else (False, "tesseract binary not found (set TESSERACT_CMD)")

    def load(self):
        import pytesseract
        if os.environ.get("TESSERACT_CMD"):
            pytesseract.pytesseract.tesseract_cmd = os.environ["TESSERACT_CMD"]

    def version(self):
        import pytesseract
        return str(pytesseract.get_tesseract_version())

    def recognize(self, crop_bgr, kind):
        import pytesseract
        cfg = f"--oem 1 --psm 7 -c tessedit_char_whitelist={_WL.get(kind, _WL['name'])}"
        d = pytesseract.image_to_data(crop_bgr, config=cfg, output_type=pytesseract.Output.DICT)
        words, confs = [], []
        for t, c in zip(d["text"], d["conf"]):
            if t.strip() and float(c) >= 0:
                words.append(t.strip())
                confs.append(float(c) / 100.0)
        if not words:
            return "", 0.0
        return "".join(words), float(np.mean(confs))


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
    """macOS only (pyobjc-framework-Vision). IMPLEMENTED BUT UNTESTED until run on the Mac."""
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
        import Vision
        from Foundation import NSData
        ok, png = cv2.imencode(".png", crop_bgr)
        data = NSData.dataWithBytes_length_(png.tobytes(), len(png))
        handler = Vision.VNImageRequestHandler.alloc().initWithData_options_(data, None)
        req = Vision.VNRecognizeTextRequest.alloc().init()
        req.setRecognitionLevel_(Vision.VNRequestTextRecognitionLevelAccurate)
        req.setUsesLanguageCorrection_(False)
        handler.performRequests_error_([req], None)
        texts, confs = [], []
        for obs in req.results() or []:
            cand = obs.topCandidates_(1)[0]
            texts.append(str(cand.string()))
            confs.append(float(cand.confidence()))
        if not texts:
            return "", 0.0
        return "".join(texts), float(np.mean(confs))

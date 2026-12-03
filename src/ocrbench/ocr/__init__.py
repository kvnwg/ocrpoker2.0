from .base import PREPROCESSORS, OCREngine, levenshtein, normalize
from .engines import AppleVisionEngine, PaddleOCREngine, RapidOCREngine, RapidOCRRecEngine, TesseractEngine, TesseractWLEngine

ENGINES = {
    "tesseract": TesseractEngine,
    "tesseract+wl": TesseractWLEngine,
    "rapidocr": RapidOCREngine,
    "rapidocr-rec": RapidOCRRecEngine,
    "paddleocr": PaddleOCREngine,
    "applevision": AppleVisionEngine,
}


def get_engine(name: str) -> OCREngine:
    return ENGINES[name]()


__all__ = ["ENGINES", "get_engine", "OCREngine", "PREPROCESSORS", "normalize", "levenshtein"]

import os
import re
import time
import numpy as np
from abc import ABC, abstractmethod
from app.config import OCR_CONFIDENCE_THRESHOLD, BARCODE_TEXT_CONFIDENCE

# Regex patterns for stamped number extraction
STAMPED_PATTERN = re.compile(r"\d{4}\s?\d{4}\s?\d{4}")
DIGIT_SEQUENCE_PATTERN = re.compile(r"\d{12,}")
LOOSE_DIGIT_PATTERN = re.compile(r"[\d\s]{14,}")

# Barcode text pattern: starts with 00 followed by 12+ digits (full barcode data)
BARCODE_TEXT_PATTERN = re.compile(r"00\d{12,}")


def _similarity(a: str, b: str) -> float:
    """Simple character-level similarity ratio."""
    if not a or not b:
        return 0.0
    matches = sum(c1 == c2 for c1, c2 in zip(a, b))
    return matches / max(len(a), len(b))


def extract_stamped_number(texts: list[str], barcode_data: str | None = None) -> str | None:
    barcode_num = barcode_data[2:14] if barcode_data and len(barcode_data) >= 14 else None

    # Search each text item individually (avoids cross-item false matches)
    candidates = []
    for text in texts:
        cleaned = re.sub(r"\s", "", text)
        # Skip texts that look like barcode data (start with 00 + many digits, or >20 chars)
        if cleaned.startswith("00") and len(cleaned) > 16:
            continue
        match = STAMPED_PATTERN.search(text)
        if match:
            digits = re.sub(r"\s", "", match.group())
            candidates.append(digits)

    # If no per-item match, try joined text as fallback
    if not candidates:
        all_text = " ".join(texts)
        match = STAMPED_PATTERN.search(all_text)
        if match:
            candidates.append(re.sub(r"\s", "", match.group()))

    if not candidates:
        all_text = " ".join(texts)
        match = DIGIT_SEQUENCE_PATTERN.search(all_text)
        if match:
            candidates.append(match.group()[:12])

    if not candidates:
        return None

    # If we have barcode data, prefer candidates that differ from barcode number
    if barcode_num and len(candidates) > 1:
        candidates.sort(key=lambda c: _similarity(c, barcode_num))
        return candidates[0]

    return candidates[0]


def extract_barcode_text(texts: list[str]) -> str | None:
    """Extract barcode data from OCR texts. Looks for text starting with '00' followed by 10+ digits."""
    for text in texts:
        cleaned = re.sub(r"\s", "", text)
        match = BARCODE_TEXT_PATTERN.search(cleaned)
        if match:
            return match.group()
    all_text = re.sub(r"\s", "", " ".join(texts))
    match = BARCODE_TEXT_PATTERN.search(all_text)
    if match:
        return match.group()
    return None


class OCREngine(ABC):
    @abstractmethod
    def name(self) -> str: ...

    @abstractmethod
    def recognize(self, img: np.ndarray) -> list[str]: ...

    def recognize_all(self, img: np.ndarray) -> list[tuple[str, float]]:
        """Return (text, confidence) pairs. Default impl delegates to recognize()."""
        return [(t, 1.0) for t in self.recognize(img)]

    def extract_stamped(self, img: np.ndarray, barcode_data: str | None = None) -> tuple[str | None, list[str], float]:
        start = time.time()
        texts = self.recognize(img)
        elapsed = time.time() - start
        stamped = extract_stamped_number(texts, barcode_data=barcode_data)
        return stamped, texts, elapsed


class PaddleOCREngine(OCREngine):
    _instance = None

    def __init__(self):
        self._reader = None

    @classmethod
    def get(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _ensure_loaded(self):
        if self._reader is None:
            from paddleocr import PaddleOCR
            self._reader = PaddleOCR(use_angle_cls=True, lang="en", show_log=False)

    def name(self) -> str:
        return "paddleocr"

    def recognize(self, img: np.ndarray) -> list[str]:
        self._ensure_loaded()
        result = self._reader.ocr(img, cls=True)
        texts = []
        if result and result[0]:
            for line in result[0]:
                text, conf = line[1]
                if conf >= OCR_CONFIDENCE_THRESHOLD:
                    texts.append(text)
        return texts

    def recognize_all(self, img: np.ndarray) -> list[tuple[str, float]]:
        self._ensure_loaded()
        result = self._reader.ocr(img, cls=True)
        pairs = []
        if result and result[0]:
            for line in result[0]:
                text, conf = line[1]
                pairs.append((text, conf))
        return pairs


class EasyOCREngine(OCREngine):
    _instance = None

    def __init__(self):
        self._reader = None

    @classmethod
    def get(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _ensure_loaded(self):
        if self._reader is None:
            import easyocr
            self._reader = easyocr.Reader(["en"], gpu=False, verbose=False)

    def name(self) -> str:
        return "easyocr"

    def recognize(self, img: np.ndarray) -> list[str]:
        self._ensure_loaded()
        results = self._reader.readtext(img)
        return [text for _, text, conf in results if conf >= OCR_CONFIDENCE_THRESHOLD]

    def recognize_all(self, img: np.ndarray) -> list[tuple[str, float]]:
        self._ensure_loaded()
        results = self._reader.readtext(img)
        return [(text, float(conf)) for _, text, conf in results]


class TesseractEngine(OCREngine):
    _instance = None

    @classmethod
    def get(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def name(self) -> str:
        return "tesseract"

    def recognize(self, img: np.ndarray) -> list[str]:
        import pytesseract
        text = pytesseract.image_to_string(img)
        return [line.strip() for line in text.split("\n") if line.strip()]


def get_engine(engine_name: str) -> OCREngine:
    engines = {
        "paddleocr": PaddleOCREngine.get,
        "easyocr": EasyOCREngine.get,
        "tesseract": TesseractEngine.get,
    }
    factory = engines.get(engine_name)
    if factory is None:
        raise ValueError(f"Unknown engine: {engine_name}. Available: {list(engines.keys())}")
    return factory()


def get_all_engines() -> list[OCREngine]:
    # EasyOCR must load before PaddleOCR to avoid DLL conflict on Windows
    return [EasyOCREngine.get(), PaddleOCREngine.get(), TesseractEngine.get()]

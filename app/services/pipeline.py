import uuid
import time
from pathlib import Path
import cv2
import numpy as np

from app.config import DEFAULT_OCR_ENGINE, BARCODE_TEXT_CONFIDENCE
from app.services.preprocessing import (
    load_image,
    resize_if_needed,
    apply_clahe,
    to_grayscale,
    adaptive_threshold,
    get_cardinal_rotations,
    generate_thumbnail,
)
from app.services.barcode_reader import read_barcode
from app.services.ocr_engines import (
    get_engine,
    extract_stamped_number,
    extract_barcode_text,
    BARCODE_TEXT_PATTERN,
)
from app.services.matcher import match


def _find_barcode_label_crop(img: np.ndarray) -> np.ndarray | None:
    """Find the white barcode label via thresholding and return a scaled crop."""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img
    _, white_mask = cv2.threshold(gray, 190, 255, cv2.THRESH_BINARY)
    contours, _ = cv2.findContours(white_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    contours = sorted(contours, key=cv2.contourArea, reverse=True)

    for c in contours[:5]:
        x, y, w, h = cv2.boundingRect(c)
        area = cv2.contourArea(c)
        aspect = w / max(h, 1)
        # Barcode label: reasonable size, roughly rectangular
        if area > 2000 and 1.5 < aspect < 8.0:
            pad = 15
            x1, y1 = max(0, x - pad), max(0, y - pad)
            x2 = min(img.shape[1], x + w + pad)
            y2 = min(img.shape[0], y + h + pad)
            crop = img[y1:y2, x1:x2]
            return cv2.resize(crop, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
    return None


def _ocr_for_all(engine, img: np.ndarray, known_barcode: str | None = None) -> tuple[str | None, str | None, list[str], float]:
    """Run OCR and extract both stamped number and barcode text."""
    start = time.time()
    all_pairs = engine.recognize_all(img)
    elapsed = time.time() - start

    # All texts (even low confidence) for barcode text
    all_texts_low = [t for t, c in all_pairs if c >= BARCODE_TEXT_CONFIDENCE]
    barcode_text = extract_barcode_text(all_texts_low)

    # Use known barcode or newly found one to filter stamped extraction
    barcode_for_filter = known_barcode or barcode_text

    # All texts above threshold for stamped number
    filtered = [t for t, c in all_pairs if c >= 0.3]
    stamped = extract_stamped_number(filtered, barcode_data=barcode_for_filter)

    all_text_strs = [t for t, _ in all_pairs]
    return stamped, barcode_text, all_text_strs, elapsed


def _analyze_with_engine(
    img: np.ndarray,
    engine,
    pyzbar_data: str | None,
) -> tuple[str | None, str | None, list[str], float]:
    """Try OCR on multiple rotations, return (stamped, barcode_data, texts, time)."""
    all_texts = []
    total_time = 0.0
    best_stamped = None
    best_barcode = pyzbar_data

    # Try all 4 rotations
    for rotated in get_cardinal_rotations(img):
        enhanced = apply_clahe(rotated)
        stamped, barcode_text, texts, elapsed = _ocr_for_all(
            engine, enhanced, known_barcode=best_barcode
        )
        all_texts.extend(texts)
        total_time += elapsed

        if stamped and not best_stamped:
            best_stamped = stamped
        if barcode_text and not best_barcode:
            best_barcode = barcode_text

        if best_stamped and best_barcode:
            break

    # If barcode still not found, try barcode label crop on each rotation
    if not best_barcode:
        for rotated in get_cardinal_rotations(img):
            crop = _find_barcode_label_crop(rotated)
            if crop is not None:
                _, barcode_text, crop_texts, elapsed = _ocr_for_all(
                    engine, crop, known_barcode=best_barcode
                )
                all_texts.extend(crop_texts)
                total_time += elapsed
                if barcode_text:
                    best_barcode = barcode_text
                    break

    # If stamped not found yet but we now have barcode, re-scan with barcode filter
    if not best_stamped and best_barcode:
        stamped = extract_stamped_number(all_texts, barcode_data=best_barcode)
        if stamped:
            best_stamped = stamped

    return best_stamped, best_barcode, all_texts, total_time


def analyze_image(
    image_path: str | Path,
    engine_name: str = DEFAULT_OCR_ENGINE,
) -> dict:
    start = time.time()
    image_path = Path(image_path)

    img = load_image(image_path)
    img = resize_if_needed(img)

    thumb_name = f"{uuid.uuid4().hex}.jpg"
    thumbnail_url = generate_thumbnail(img, thumb_name)

    # Try pyzbar first
    barcode_result = read_barcode(img)
    pyzbar_data = barcode_result["data"] if barcode_result else None

    # OCR for stamped number and barcode text
    engine = get_engine(engine_name)
    stamped, barcode_data, all_texts, ocr_time = _analyze_with_engine(
        img, engine, pyzbar_data
    )

    result = match(stamped, barcode_data)
    total_time = time.time() - start

    return {
        **result,
        "filename": image_path.name,
        "thumbnail": thumbnail_url,
        "ocr_engine": engine_name,
        "ocr_texts": all_texts,
        "ocr_time_s": round(ocr_time, 3),
        "total_time_s": round(total_time, 3),
        "barcode_raw": barcode_data,
    }


def benchmark_image(image_path: str | Path) -> dict:
    image_path = Path(image_path)
    img = load_image(image_path)
    img = resize_if_needed(img)

    thumb_name = f"{uuid.uuid4().hex}.jpg"
    thumbnail_url = generate_thumbnail(img, thumb_name)

    barcode_result = read_barcode(img)
    pyzbar_data = barcode_result["data"] if barcode_result else None

    from app.services.ocr_engines import get_all_engines

    engine_results = []
    for engine in get_all_engines():
        try:
            stamped, barcode_data, texts, ocr_time = _analyze_with_engine(
                img, engine, pyzbar_data
            )
            result = match(stamped, barcode_data)
            engine_results.append({
                "engine": engine.name(),
                "stamped_number": result["stamped_number"],
                "barcode_number": result["barcode_number"],
                "status": result["status"],
                "match": result["match"],
                "detail": result["detail"],
                "ocr_texts": texts,
                "ocr_time_s": round(ocr_time, 3),
            })
        except Exception as e:
            engine_results.append({
                "engine": engine.name(),
                "status": "error",
                "match": False,
                "detail": f"Engine error: {str(e)}",
                "ocr_time_s": 0,
                "ocr_texts": [],
                "stamped_number": None,
                "barcode_number": None,
            })

    return {
        "filename": image_path.name,
        "thumbnail": thumbnail_url,
        "barcode_raw": pyzbar_data,
        "engines": engine_results,
    }

import cv2
import numpy as np
from PIL import Image
from pathlib import Path

from app.config import MAX_IMAGE_SIZE, CLAHE_CLIP_LIMIT, CLAHE_TILE_GRID, THUMBNAIL_SIZE, THUMBNAIL_DIR


def load_image(path: str | Path) -> np.ndarray:
    img = cv2.imread(str(path))
    if img is None:
        raise ValueError(f"Could not load image: {path}")
    return img


def resize_if_needed(img: np.ndarray) -> np.ndarray:
    h, w = img.shape[:2]
    if max(h, w) <= MAX_IMAGE_SIZE:
        return img
    scale = MAX_IMAGE_SIZE / max(h, w)
    new_w, new_h = int(w * scale), int(h * scale)
    return cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)


def get_cardinal_rotations(img: np.ndarray) -> list[np.ndarray]:
    rotations = [img]
    for k in (1, 2, 3):
        rotations.append(np.rot90(img, k))
    return rotations


def apply_clahe(img: np.ndarray) -> np.ndarray:
    if len(img.shape) == 3:
        lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
    else:
        l = img
        a = b = None

    clahe = cv2.createCLAHE(clipLimit=CLAHE_CLIP_LIMIT, tileGridSize=CLAHE_TILE_GRID)
    l = clahe.apply(l)

    if a is not None:
        lab = cv2.merge([l, a, b])
        return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
    return l


def to_grayscale(img: np.ndarray) -> np.ndarray:
    if len(img.shape) == 3:
        return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return img


def adaptive_threshold(gray: np.ndarray) -> np.ndarray:
    return cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 10
    )


def multi_threshold(gray: np.ndarray) -> list[np.ndarray]:
    results = []
    results.append(adaptive_threshold(gray))
    _, otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    results.append(otsu)
    for thresh_val in (100, 127, 150):
        _, binary = cv2.threshold(gray, thresh_val, 255, cv2.THRESH_BINARY)
        results.append(binary)
    return results


def generate_thumbnail(img: np.ndarray, filename: str) -> str:
    thumb_path = THUMBNAIL_DIR / filename
    pil_img = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    pil_img.thumbnail(THUMBNAIL_SIZE)
    pil_img.save(str(thumb_path), "JPEG", quality=85)
    return f"/static/thumbnails/{filename}"

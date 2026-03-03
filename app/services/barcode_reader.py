import cv2
import numpy as np
from pyzbar.pyzbar import decode, ZBarSymbol

from app.services.preprocessing import (
    to_grayscale,
    get_cardinal_rotations,
    multi_threshold,
)


def decode_barcodes(img: np.ndarray) -> list[dict]:
    results = decode(img, symbols=[ZBarSymbol.CODE128, ZBarSymbol.EAN13, ZBarSymbol.CODE39, ZBarSymbol.CODABAR, ZBarSymbol.I25])
    if not results:
        results = decode(img)
    return [
        {
            "data": r.data.decode("utf-8", errors="replace"),
            "type": r.type,
            "rect": {
                "x": r.rect.left,
                "y": r.rect.top,
                "w": r.rect.width,
                "h": r.rect.height,
            },
        }
        for r in results
    ]


def read_barcode(img: np.ndarray) -> dict | None:
    # Try original image
    results = decode_barcodes(img)
    if results:
        return results[0]

    # Try grayscale
    gray = to_grayscale(img)
    results = decode_barcodes(gray)
    if results:
        return results[0]

    # Try multiple threshold levels on grayscale
    for thresh_img in multi_threshold(gray):
        results = decode_barcodes(thresh_img)
        if results:
            return results[0]

    # Try all 4 cardinal rotations
    for rotated in get_cardinal_rotations(img):
        results = decode_barcodes(rotated)
        if results:
            return results[0]

        rot_gray = to_grayscale(rotated)
        for thresh_img in multi_threshold(rot_gray):
            results = decode_barcodes(thresh_img)
            if results:
                return results[0]

    return None

from app.config import BARCODE_DATA_START, BARCODE_DATA_LENGTH


def normalize_stamped(stamped: str) -> str:
    return stamped.replace(" ", "").strip()


def extract_barcode_number(barcode_data: str) -> str:
    return barcode_data[BARCODE_DATA_START : BARCODE_DATA_START + BARCODE_DATA_LENGTH]


def match(stamped_raw: str | None, barcode_data: str | None) -> dict:
    if stamped_raw is None and barcode_data is None:
        return {
            "status": "error",
            "match": False,
            "detail": "Both barcode and stamped number could not be read",
            "stamped_number": None,
            "barcode_number": None,
        }

    if barcode_data is None:
        return {
            "status": "error",
            "match": False,
            "detail": "Barcode could not be read",
            "stamped_number": normalize_stamped(stamped_raw) if stamped_raw else None,
            "barcode_number": None,
        }

    if stamped_raw is None:
        barcode_num = extract_barcode_number(barcode_data)
        return {
            "status": "error",
            "match": False,
            "detail": "Stamped number could not be read by OCR",
            "stamped_number": None,
            "barcode_number": barcode_num,
        }

    stamped = normalize_stamped(stamped_raw)
    barcode_num = extract_barcode_number(barcode_data)

    if len(barcode_data) < BARCODE_DATA_START + BARCODE_DATA_LENGTH:
        return {
            "status": "error",
            "match": False,
            "detail": f"Barcode data too short ({len(barcode_data)} chars): '{barcode_data}'",
            "stamped_number": stamped,
            "barcode_number": barcode_data,
        }

    is_match = stamped == barcode_num
    return {
        "status": "pass" if is_match else "fail",
        "match": is_match,
        "detail": (
            f"Match: stamped '{stamped}' == barcode '{barcode_num}'"
            if is_match
            else f"Mismatch: stamped '{stamped}' != barcode '{barcode_num}'"
        ),
        "stamped_number": stamped,
        "barcode_number": barcode_num,
    }

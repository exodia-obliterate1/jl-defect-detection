from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "app" / "static" / "uploads"
THUMBNAIL_DIR = BASE_DIR / "app" / "static" / "thumbnails"
DATA_DIR = BASE_DIR / "data"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
THUMBNAIL_DIR.mkdir(parents=True, exist_ok=True)

# Barcode parsing
BARCODE_PREFIX = "00"
BARCODE_DATA_START = 2
BARCODE_DATA_LENGTH = 12

# Stamped number
STAMPED_NUMBER_LENGTH = 12

# Image preprocessing
MAX_IMAGE_SIZE = 2000  # Max dimension in pixels for resizing
CLAHE_CLIP_LIMIT = 3.0
CLAHE_TILE_GRID = (8, 8)

# OCR settings
DEFAULT_OCR_ENGINE = "paddleocr"
OCR_CONFIDENCE_THRESHOLD = 0.3

# Barcode text OCR (lower threshold since barcode label text is small)
BARCODE_TEXT_CONFIDENCE = 0.05

# Batch limits
MAX_BATCH_SIZE = 50

# Thumbnail
THUMBNAIL_SIZE = (300, 300)

# Allowed image extensions
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".tif", ".webp"}

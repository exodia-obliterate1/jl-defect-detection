"""CLI benchmark: runs all 3 OCR engines against images in data/ directory."""
import sys
import time
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import DATA_DIR, ALLOWED_EXTENSIONS
from app.services.pipeline import benchmark_image


def find_images(directory: Path) -> list[Path]:
    images = []
    for ext in ALLOWED_EXTENSIONS:
        images.extend(directory.rglob(f"*{ext}"))
    return sorted(images)


def main():
    images = find_images(DATA_DIR)
    if not images:
        print(f"No images found in {DATA_DIR}")
        sys.exit(1)

    print(f"Found {len(images)} images in {DATA_DIR}\n")
    print("=" * 80)

    engine_stats = {}
    for img_path in images:
        print(f"\nImage: {img_path.relative_to(DATA_DIR)}")
        print("-" * 60)

        result = benchmark_image(img_path)
        print(f"  Barcode raw: {result['barcode_raw'] or '(not detected)'}")

        for eng in result["engines"]:
            name = eng["engine"]
            if name not in engine_stats:
                engine_stats[name] = {"correct": 0, "total": 0, "time": 0.0}
            engine_stats[name]["total"] += 1
            engine_stats[name]["time"] += eng["ocr_time_s"]
            if eng["status"] == "pass":
                engine_stats[name]["correct"] += 1

            status_icon = {"pass": "PASS", "fail": "FAIL", "error": "ERR "}[eng["status"]]
            print(f"  [{status_icon}] {name:12s} | stamped={eng['stamped_number'] or '-':14s} | "
                  f"barcode={eng['barcode_number'] or '-':14s} | {eng['ocr_time_s']:.3f}s | {eng['detail']}")

    print("\n" + "=" * 80)
    print("\nSummary:")
    print(f"{'Engine':14s} {'Accuracy':>10s} {'Avg Time':>10s}")
    print("-" * 36)
    for name, stats in engine_stats.items():
        acc = stats["correct"] / stats["total"] * 100 if stats["total"] else 0
        avg_t = stats["time"] / stats["total"] if stats["total"] else 0
        print(f"{name:14s} {acc:9.1f}% {avg_t:9.3f}s")


if __name__ == "__main__":
    main()

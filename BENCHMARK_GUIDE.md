# Benchmark Results Guide

## How to Read the Benchmark Output

When you run a benchmark (via the web UI "Benchmark" tab or the CLI `python benchmark/run_benchmark.py`), each image is tested against all three OCR engines. Here's how to interpret the results:

### Per-Image Results

```
Image: correct\IMG-20260303-WA0039.jpg
------------------------------------------------------------
  Barcode raw: (not detected)
  [PASS] paddleocr    | stamped=511832100105   | barcode=511832100105   | 21.6s
  [ERR ] easyocr      | stamped=511832100105   | barcode=-              | 31.2s
  [ERR ] tesseract    | stamped=-              | barcode=-              | 4.4s
```

| Column | Meaning |
|--------|---------|
| **Barcode raw** | Whether pyzbar (traditional barcode scanner) could decode the barcode. `(not detected)` means pyzbar failed and the system falls back to OCR-based barcode text reading. |
| **Status** `[PASS]` | Stamped number matches barcode number — product is correctly labeled. |
| **Status** `[FAIL]` | Stamped number does NOT match barcode — wrong barcode was applied (defect). |
| **Status** `[ERR ]` | Engine could not read either the stamped number, the barcode, or both. |
| **stamped=** | The 12-digit number the engine read from the stamped text on the metal surface. |
| **barcode=** | The 12-digit number extracted from barcode data (positions 2-14 of the barcode string, stripping the `00` prefix). |
| **Time** | How long the OCR engine took (includes trying multiple rotations and image enhancements). |

### The Matching Logic

1. The stamped number (e.g., `5118 3210 0105`) is cleaned to `511832100105`
2. The barcode data (e.g., `00511832100105B0J...`) has positions [2:14] extracted → `511832100105`
3. If these match → **PASS**. If they differ → **FAIL**.

### Summary Table

```
Engine           Accuracy   Avg Time
------------------------------------
paddleocr           50.0%    11.529s
easyocr              0.0%    49.992s
tesseract            0.0%     3.671s
```

**Important**: "Accuracy" here counts images where the engine returned `PASS` (a match). It does NOT directly measure correctness — a `FAIL` result can be perfectly correct if the barcode truly doesn't match. To properly evaluate:

- A good engine gets **PASS on correctly-labeled products** and **FAIL on mislabeled products**
- An engine showing `ERR` means it couldn't read the image (neither right nor wrong, just unable)

## Benchmark Results (Sample Images)

### Correct Image (IMG-20260303-WA0039.jpg)
This product has matching stamped number and barcode.

| Engine | Stamped | Barcode | Result | Time |
|--------|---------|---------|--------|------|
| **PaddleOCR** | 511832100105 | 511832100105 | **PASS** | 21.6s |
| EasyOCR | 511832100105 | *(unreadable)* | ERROR | 31.2s |
| Tesseract | *(unreadable)* | *(unreadable)* | ERROR | 4.4s |

### Incorrect Image (IMG-20260303-WA0038.jpg)
This product has a mismatched barcode (wrong sticker applied).

| Engine | Stamped | Barcode | Result | Time |
|--------|---------|---------|--------|------|
| **PaddleOCR** | 511832100105 | 552732100105 | **FAIL** | 1.5s |
| EasyOCR | 511832100105 | 552732100105 | FAIL | 68.8s |
| Tesseract | 003527321001 | 552732100105 | FAIL | 3.0s |

## Engine Comparison

### PaddleOCR (Default - Recommended)
- **Accuracy**: Best — only engine to correctly handle both sample images
- **Speed**: ~11.5s average (fast when barcode is found by pyzbar)
- **Barcode label reading**: Can read the small text on barcode labels via OCR crop+zoom
- **Tradeoff**: Requires PaddlePaddle framework (~100MB)

### EasyOCR
- **Accuracy**: Good for stamped numbers, cannot read barcode label text on some images
- **Speed**: Slowest (~50s average, tries all rotations)
- **Strength**: Very accurate stamped number reading
- **Tradeoff**: Cannot read the small barcode label text, slow inference

### Tesseract
- **Accuracy**: Poor on these industrial images
- **Speed**: Fastest (~3.7s) but mostly because it fails quickly
- **Tradeoff**: Designed for document OCR, not industrial part photos

## Why PaddleOCR is the Default

PaddleOCR is selected as the default engine because it is the **only engine that can both**:
1. Read the stamped number from the metal surface
2. Read the barcode label text (small print on the white sticker)

This dual capability means it can verify matches even when the traditional barcode scanner (pyzbar) fails — which is common with WhatsApp-compressed photos.

## Tips for Better Results

1. **Take higher resolution photos** — WhatsApp compresses images significantly. Using the camera app directly gives much better barcode readability.
2. **Ensure the barcode label is visible and in focus** — the barcode label text is the most challenging part to read.
3. **Keep the image roughly upright** — the system tries 4 cardinal rotations (0/90/180/270) but photos at 45° angles may be harder.
4. **Good lighting** — avoid shadows across the barcode label or stamped text.
5. **pyzbar works on high-quality images** — if you can provide crisp photos, the traditional barcode scanner gives instant, highly accurate results.

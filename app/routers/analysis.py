import uuid
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, Form, HTTPException

from app.config import UPLOAD_DIR, ALLOWED_EXTENSIONS, MAX_BATCH_SIZE, DEFAULT_OCR_ENGINE
from app.models.schemas import AnalysisResult, BatchResponse
from app.services.pipeline import analyze_image

router = APIRouter(prefix="/api", tags=["analysis"])


def _validate_and_save(file: UploadFile) -> Path:
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, f"Invalid file type '{ext}'. Allowed: {ALLOWED_EXTENSIONS}")
    save_name = f"{uuid.uuid4().hex}{ext}"
    save_path = UPLOAD_DIR / save_name
    content = file.file.read()
    save_path.write_bytes(content)
    return save_path


@router.post("/analyze", response_model=AnalysisResult)
async def analyze_single(
    file: UploadFile = File(...),
    engine: str = Form(DEFAULT_OCR_ENGINE),
):
    save_path = _validate_and_save(file)
    try:
        result = analyze_image(save_path, engine_name=engine)
        return AnalysisResult(**result)
    except Exception as e:
        raise HTTPException(500, f"Analysis failed: {str(e)}")


@router.post("/batch", response_model=BatchResponse)
async def analyze_batch(
    files: list[UploadFile] = File(...),
    engine: str = Form(DEFAULT_OCR_ENGINE),
):
    if len(files) > MAX_BATCH_SIZE:
        raise HTTPException(400, f"Too many files. Maximum is {MAX_BATCH_SIZE}.")

    results = []
    for file in files:
        save_path = _validate_and_save(file)
        try:
            result = analyze_image(save_path, engine_name=engine)
            results.append(AnalysisResult(**result))
        except Exception as e:
            results.append(AnalysisResult(
                filename=file.filename,
                status="error",
                match=False,
                detail=str(e),
                stamped_number=None,
                barcode_number=None,
                barcode_raw=None,
                thumbnail="",
                ocr_engine=engine,
                ocr_texts=[],
                ocr_time_s=0,
                total_time_s=0,
            ))

    passed = sum(1 for r in results if r.status == "pass")
    failed = sum(1 for r in results if r.status == "fail")
    errors = sum(1 for r in results if r.status == "error")

    return BatchResponse(
        results=results,
        total=len(results),
        passed=passed,
        failed=failed,
        errors=errors,
    )

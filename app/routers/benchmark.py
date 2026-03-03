import uuid
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.config import UPLOAD_DIR, ALLOWED_EXTENSIONS, MAX_BATCH_SIZE
from app.models.schemas import BenchmarkResult, BenchmarkResponse
from app.services.pipeline import benchmark_image

router = APIRouter(prefix="/api", tags=["benchmark"])


@router.post("/benchmark", response_model=BenchmarkResponse)
async def benchmark(files: list[UploadFile] = File(...)):
    if len(files) > MAX_BATCH_SIZE:
        raise HTTPException(400, f"Too many files. Maximum is {MAX_BATCH_SIZE}.")

    results = []
    for file in files:
        ext = Path(file.filename).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(400, f"Invalid file type '{ext}'.")
        save_name = f"{uuid.uuid4().hex}{ext}"
        save_path = UPLOAD_DIR / save_name
        content = file.file.read()
        save_path.write_bytes(content)

        try:
            result = benchmark_image(save_path)
            results.append(BenchmarkResult(**result))
        except Exception as e:
            raise HTTPException(500, f"Benchmark failed for {file.filename}: {str(e)}")

    return BenchmarkResponse(results=results)

from pydantic import BaseModel


class AnalysisResult(BaseModel):
    filename: str
    status: str  # "pass", "fail", "error"
    match: bool
    detail: str
    stamped_number: str | None
    barcode_number: str | None
    barcode_raw: str | None
    thumbnail: str
    ocr_engine: str
    ocr_texts: list[str]
    ocr_time_s: float
    total_time_s: float


class BatchResponse(BaseModel):
    results: list[AnalysisResult]
    total: int
    passed: int
    failed: int
    errors: int


class EngineResult(BaseModel):
    engine: str
    stamped_number: str | None
    barcode_number: str | None
    status: str
    match: bool
    detail: str
    ocr_texts: list[str]
    ocr_time_s: float


class BenchmarkResult(BaseModel):
    filename: str
    thumbnail: str
    barcode_raw: str | None
    engines: list[EngineResult]


class BenchmarkResponse(BaseModel):
    results: list[BenchmarkResult]

"""FastAPI routes for single reviews, batch CSVs, and model evaluation."""

import csv
import logging
import os
from collections import Counter
from contextlib import asynccontextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, FastAPI, HTTPException, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse

from reviewscope.ml.predict import MAX_CSV_BYTES, Predictor, classify_reviews, export_reviews, load_predictor, read_reviews

from .evidence import model_info, read_evaluation
from .schemas import BatchResult, BatchSummary, Evaluation, ModelInfo, Prediction, ReviewInput, RuntimeInfo

ROOT = Path(__file__).resolve().parents[2]
SAMPLE = ROOT / "data" / "samples" / "reviews_sample.csv"
MODEL_UNAVAILABLE = "Mô hình chưa sẵn sàng. Vui lòng kiểm tra cấu hình API."
logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api")


@dataclass
class Runtime:
    predictor: Predictor | None = None
    model: ModelInfo | None = None
    evaluation: Evaluation | None = None


def load_runtime(directory: Path) -> Runtime:
    try:
        predictor = load_predictor(directory)
        model = model_info(predictor.metadata)
    except Exception:
        logger.exception("Could not load the configured sentiment bundle")
        return Runtime()

    try:
        evaluation = read_evaluation(directory, predictor.metadata, model)
    except FileNotFoundError:
        evaluation = None
    except (OSError, ValueError, KeyError, csv.Error):
        logger.warning("Could not read saved evaluation from the sentiment bundle", exc_info=True)
        evaluation = None
    return Runtime(predictor, model, evaluation)


def get_predictor(request: Request) -> Predictor:
    if (predictor := request.app.state.runtime.predictor) is None:
        raise HTTPException(503, MODEL_UNAVAILABLE)
    return predictor


def run_inference(action, *args):
    try:
        return action(*args)
    except Exception:
        logger.exception("Sentiment inference failed")
        raise HTTPException(500, "Không thể phân tích đánh giá. Vui lòng thử lại.") from None


@router.get("/health", response_model=RuntimeInfo)
def health(request: Request) -> RuntimeInfo:
    runtime = request.app.state.runtime
    return RuntimeInfo(status="ready" if runtime.predictor else "unavailable", model=runtime.model)


@router.post("/predict", response_model=Prediction)
def predict(body: ReviewInput, request: Request) -> Prediction:
    if not body.text.strip():
        raise HTTPException(422, "Cần nhập nội dung đánh giá.")
    predictor = get_predictor(request)
    return Prediction(label=run_inference(predictor.predict, [body.text])[0])


@router.post(
    "/predict/batch", response_model=BatchResult, response_model_exclude_none=True,
    responses={200: {"content": {"text/csv": {"schema": {"type": "string"}}}}},
    openapi_extra={"requestBody": {"required": True, "content": {
        "text/csv": {"schema": {"type": "string", "format": "binary"}},
    }}},
)
async def predict_batch(request: Request, format: Literal["json", "csv"] = "json"):
    predictor = get_predictor(request)
    if request.headers.get("content-type", "").partition(";")[0].strip().lower() != "text/csv":
        raise HTTPException(415, "Vui lòng gửi tệp với Content-Type text/csv.")
    data = bytearray()
    async for chunk in request.stream():
        if len(data) + len(chunk) > MAX_CSV_BYTES:
            raise HTTPException(413, "Tệp CSV vượt giới hạn 2 MB.")
        data.extend(chunk)
    try:
        reviews = await run_in_threadpool(read_reviews, bytes(data))
    except ValueError as error:
        raise HTTPException(422, str(error)) from None
    rows = await run_in_threadpool(run_inference, classify_reviews, predictor, reviews)
    if format == "csv":
        exported = await run_in_threadpool(export_reviews, rows)
        return Response(exported, media_type="text/csv", headers={
            "Content-Disposition": 'attachment; filename="sentiment_results.csv"',
        })
    counts = Counter(row["predicted_label"] for row in rows)
    return BatchResult(rows=rows, summary=BatchSummary(
        total=len(rows), positive=counts["positive"], negative=counts["negative"], errors=counts[""],
    ))


@router.get("/sample.csv", response_class=FileResponse)
def sample() -> FileResponse:
    return FileResponse(SAMPLE, media_type="text/csv", filename="reviews_sample.csv")


@router.get("/evaluation", response_model=Evaluation)
def evaluation(request: Request) -> Evaluation:
    get_predictor(request)
    if (result := request.app.state.runtime.evaluation) is None:
        raise HTTPException(404, "Chưa có kết quả kiểm thử cho mô hình này.")
    return result


def create_app(artifacts: Path | None = None) -> FastAPI:
    directory = artifacts if artifacts is not None else Path(
        os.environ.get("SENTIMENT_ARTIFACTS", ROOT / "artifacts" / "demo-v3")
    )

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.runtime = await run_in_threadpool(load_runtime, directory)
        yield

    app = FastAPI(title="ReviewScope API", version="1.0.0", lifespan=lifespan)

    @app.exception_handler(RequestValidationError)
    async def invalid_request(_request: Request, exc: RequestValidationError) -> JSONResponse:
        message = "Yêu cầu không đúng định dạng."
        if any(error["loc"] == ("body", "text") for error in exc.errors()):
            message = "Vui lòng nhập nội dung dạng văn bản, tối đa 5.000 ký tự."
        return JSONResponse(status_code=422, content={"detail": message})

    app.include_router(router)
    return app


app = create_app()

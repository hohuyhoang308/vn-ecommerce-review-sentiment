from typing import Literal

from pydantic import BaseModel, Field, FiniteFloat

from reviewscope.ml.predict import MAX_CHARS

Label = Literal["negative", "positive"]


class ReviewInput(BaseModel):
    text: str = Field(max_length=MAX_CHARS)


class Prediction(BaseModel):
    label: Label


class BatchRow(BaseModel):
    review_id: str | None = None
    text: str
    predicted_label: Label | Literal[""]
    status: Literal["ok", "error"]
    error_reason: str


class BatchSummary(BaseModel):
    total: int
    positive: int
    negative: int
    errors: int


class BatchResult(BaseModel):
    summary: BatchSummary
    rows: list[BatchRow]


class ModelInfo(BaseModel):
    name: str
    dataset: str
    train_sources: dict[str, int]


class RuntimeInfo(BaseModel):
    status: Literal["ready", "unavailable"]
    model: ModelInfo | None


class ModelScores(BaseModel):
    id: str
    name: str
    selected: bool
    macro_f1: FiniteFloat = Field(ge=0, le=1)
    accuracy: FiniteFloat = Field(ge=0, le=1)
    recall_negative: FiniteFloat = Field(ge=0, le=1)


class Evaluation(BaseModel):
    model: ModelInfo
    scores: list[ModelScores]
    labels: tuple[Label, Label]
    matrix: tuple[tuple[int, int], tuple[int, int]]
    test_rows: int

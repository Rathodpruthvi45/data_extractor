from enum import Enum

from pydantic import BaseModel


class Status(str, Enum):
    RECEIVED = "received"
    PROCESSING = "processing"
    NEEDS_REVIEW = "needs_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    FAILED = "failed"


class Issue(BaseModel):
    code: str
    field: str | None
    message: str


class DocumentResult(BaseModel):
    document_id: str
    data: dict | None = None
    file_hash: str
    status: Status
    issues: list[Issue]
    schema_version: str
    prompt_version: str
    model_name: str

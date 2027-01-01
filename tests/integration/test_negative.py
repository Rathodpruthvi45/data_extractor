from app.domain.result import Status
from app.pipeline.orchestrator import process


def test_blank_invoice_goes_to_review():
    result = process("eval/negative/doc_03.pdf")
    assert result.status == Status.NEEDS_REVIEW

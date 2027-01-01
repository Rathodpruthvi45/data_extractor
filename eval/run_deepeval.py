from pathlib import Path

from deepeval import evaluate
from deepeval.metrics import BaseMetric
from deepeval.test_case import LLMTestCase

from app.document_types.invoice.schema import Invoice
from app.pipeline.orchestrator import process


class FieldMatch(BaseMetric):
    def __init__(self, field: str):
        self.field = field
        self.threshold = 1.0

    def measure(self, test_case: LLMTestCase) -> float:
        expected = Invoice.model_validate_json(test_case.expected_output)
        want = getattr(expected, self.field)
        got = None
        if test_case.actual_output != "null":
            actual = Invoice.model_validate_json(test_case.actual_output)
            got = getattr(actual, self.field)
        self.success = test_case.actual_output != "null" and got == want
        self.score = 1.0 if self.success else 0.0
        self.reason = f"expected {want}, got {got}"
        return self.score

    async def a_measure(self, test_case: LLMTestCase, *args, **kwargs) -> float:
        return self.measure(test_case)

    def is_successful(self) -> bool:
        return self.success

    @property
    def __name__(self):
        return f"match_{self.field}"


def build_cases() -> list[LLMTestCase]:
    cases = []
    for label in sorted(Path("eval/datasets").glob("*.json")):
        result = process(str(label.with_suffix(".pdf")))
        data = Invoice.model_validate(result.data) if result.data else None
        cases.append(
            LLMTestCase(
                input=label.stem,
                actual_output=data.model_dump_json() if data else "null",
                expected_output=label.read_text(encoding="utf-8"),
            )
        )
    return cases


if __name__ == "__main__":
    evaluate(
        test_cases=build_cases(),
        metrics=[FieldMatch(f) for f in Invoice.model_fields],
    )

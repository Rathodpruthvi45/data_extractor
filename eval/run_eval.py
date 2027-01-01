import json
from collections import Counter
from pathlib import Path

from app.document_types.invoice.schema import Invoice
from app.domain.result import Status
from app.pipeline.orchestrator import process

DATASET = Path("eval/datasets")


def main():
    correct = Counter()
    total = approved = silent_errors = 0

    for label_path in sorted(DATASET.glob("*.json")):
        expected = Invoice.model_validate_json(label_path.read_text(encoding="utf-8"))
        result = process(str(label_path.with_suffix(".pdf")))
        actual = Invoice.model_validate(result.data) if result.data else None
        total += 1

        wrong = []
        for field in Invoice.model_fields:
            if actual and getattr(actual, field) == getattr(expected, field):
                correct[field] += 1
            else:
                wrong.append(field)
                got = getattr(actual, field) if actual else None
                print(
                    f"    {field}: expected {getattr(expected, field)!r}, "
                    f"got {got!r}"
                )

        if result.status == Status.APPROVED:
            approved += 1
            if wrong:
                silent_errors += 1

        print(label_path.stem, result.status.value, "wrong:", wrong)
        for issue in result.issues:
            print("   ", issue.code, issue.message)

    if total == 0:
        print("No labels found")
        return

    print("\nField accuracy")
    for field in Invoice.model_fields:
        print(f"  {field:15} {correct[field]}/{total}")

    report = {"documents": total, "approved": approved, "silent_errors": silent_errors}
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

import hashlib
import os
import sys
import uuid
from pathlib import Path

from app.domain.result import DocumentResult, Issue, Status
from app.pipeline.extraction import extract
from app.pipeline.normalization import normalize
from app.pipeline.parsing.pdf_text import read_pages, to_prompt_text
from app.pipeline.validation import validate

SCHEMA_VERSION = "invoice-v1"
PROMPT_VERSION = "prompt_v1"


def process(path: str) -> DocumentResult:
    file_hash = hashlib.sha256(Path(path).read_bytes()).hexdigest()

    status, issues, data = Status.NEEDS_REVIEW, [], None

    try:
        pages = read_pages(path)
    except ValueError as e:
        issues = [Issue(code="NEEDS_OCR", field=None, message=str(e))]
    except Exception as e:
        status = Status.FAILED
        issues = [Issue(code="PARSE_ERROR", field=None, message=str(e))]
    else:
        try:
            extraction = extract(to_prompt_text(pages))
            invoice, issues = normalize(extraction)
            if invoice:
                data = invoice.model_dump(mode="json")
                issues = validate(invoice)
                if not issues:
                    status = Status.APPROVED
        except Exception as e:
            status = Status.FAILED
            issues = [Issue(code="EXTRACTION_ERROR", field=None, message=str(e))]
    return DocumentResult(
        document_id=str(uuid.uuid4()),
        file_hash=file_hash,
        status=status,
        issues=issues,
        data=data,
        schema_version=SCHEMA_VERSION,
        prompt_version=PROMPT_VERSION,
        model_name=os.environ["MODEL_NAME"],
    )


if __name__ == "__main__":
    print(process(sys.argv[1]).model_dump_json(indent=2))

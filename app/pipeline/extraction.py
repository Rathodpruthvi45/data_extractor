from pathlib import Path
from app.llm.client import get_llm
from app.document_types.invoice.schema import InvoiceExtraction

PROMPT = Path("app/document_types/invoice/prompt_v2.txt")


def extract(text: str) -> InvoiceExtraction:
    llm = get_llm().with_structured_output(InvoiceExtraction, method="json_schema")
    result = llm.invoke(
        [
            ("system", PROMPT.read_text(encoding="utf-8")),
            ("human", text),
        ]
    )
    if result is None:  # the doc_07 crash
        raise ValueError("model returned no structured output")
    return result

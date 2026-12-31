from pathlib import Path
from app.llm.client import get_llm
from app.document_types.invoice.schema import InvoiceExtraction

PROMPT =Path("app/document_types/invoice/prompt_v1.txt")

def extract(text:str)->InvoiceExtraction:
    llm=get_llm().with_structured_output(
        InvoiceExtraction,method='function_calling'
    )

    return llm.invoke(
        [
            ("system", PROMPT.read_text(encoding="utf-8")),
            ("human", text),
        ]
    )




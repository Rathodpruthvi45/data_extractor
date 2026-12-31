from app.pipeline.parsing.pdf_text import read_pages, to_prompt_text
from app.pipeline.extraction import extract
from app.pipeline.normalization import normalize
from app.pipeline.validation import validate

pages = read_pages("eval/datasets/pdf/doc_001.pdf")

result = extract(to_prompt_text(pages))

invoice, issues = normalize(result)

print(validate(invoice))

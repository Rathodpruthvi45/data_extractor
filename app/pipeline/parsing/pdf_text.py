
from pathlib import Path
import pymupdf


def read_pages(path: str) -> list[str]:
    with pymupdf.open(path) as doc:
        pages=[page.get_text(sort=True) for page in doc]

        if not any(p.strip() for p in pages):
            raise ValueError("No text layer: needs OCR")
        return pages

def to_prompt_text(pages: list[str]) -> str:
    return "\n\n".join(
        f"--- PAGE {i} ---\n{text}" for i, text in enumerate(pages, start=1)
    )





if __name__ == "__main__":


    PROJECT_ROOT=Path(__file__).resolve().parents[3]
    
    main_folder=PROJECT_ROOT/"eval"/"datasets"/"pdf"/"doc_001.pdf"
    invoice=read_pages(main_folder)
    print(invoice)




    




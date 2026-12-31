from pathlib import Path

folder = Path("./eval/datasets/pdf")


for idx, pdf in enumerate(sorted(folder.glob("*.pdf")), start=1):
    print(pdf)
    new_name = folder / f"doc_{idx:03d}.pdf"
    pdf.rename(new_name)

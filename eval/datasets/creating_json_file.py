import json
from pathlib import Path

output_dir = Path("json_files")
output_dir.mkdir(exist_ok=True)

for i in range(1, 11):
    data = {
  "invoice_number": "INV-001",
  "invoice_date": "2026-04-03",
  "vendor_name": "ABC Traders",
  "currency": "INR",
  "subtotal": "1000.00",
  "taxes": [
    {"name": "CGST", "amount": "90.00"},
    {"name": "SGST", "amount": "90.00"}
  ],
  "total": "1180.00",
  "line_items": [
    {"description": "Printer paper", "quantity": "4", "unit_price": "250.00", "amount": "1000.00"}
  ]
}
    file_path = output_dir / f"doc_{i:02d}.json"
    file_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
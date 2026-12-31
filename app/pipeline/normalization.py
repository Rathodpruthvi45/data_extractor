import re
from datetime import datetime,date
from decimal import Decimal

from app.document_types.invoice.schema import Found, Invoice, InvoiceExtraction
from app.domain.result import Issue


DATE_FORMATS = ("%Y-%m-%d", "%b %d %Y", "%b %d, %Y", "%B %d, %Y",
                "%d %b %Y", "%d %B %Y", "%d-%b-%Y")

CURRENCIES = {"$": "USD", "USD": "USD", "₹": "INR", "RS": "INR", "INR": "INR"}


def to_amount(raw:str)->Decimal:
    text=re.sub(r"(?i)rs\.?|inr|usd|[₹$\s]", "", raw)
    if not re.fullmatch(r"-?(\d+|\d{1,3}(,\d{2,3})*,\d{3})(\.\d+)?", text):
        raise ValueError(f"cannot read amount: {raw!r}")
    return Decimal(text.replace(",", ""))


def to_date(raw:str)->date:
    print(raw)
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(raw.strip(), fmt).date()
        except ValueError as e:
            pass
        raise ValueError(f"unknown or ambiguous date: {raw!r}")




def normalize(x: InvoiceExtraction):
    issues: list[Issue] = []

    def read(found:Found,field:str,convert=str.strip,required=False):
        if not found.raw or not found.raw.strip():
            if required:
                issues.append(Issue(code="MISSING",field=field,message=f"{field} is missing"))
            return None


        try:
            return convert(found.raw)
        except ValueError as e :
            issues.append(Issue(code="UNREADABLE", field=field, message=str(e)))
            return None

    currency=x.currency
    symbol = re.search(r"[$₹]", x.total.raw or "")

    if not currency.raw and symbol:
        currency=Found(raw=symbol.group(),evidence=x.total.evidence,page=x.total.page)

    discount =read(x.discount, "discount", to_amount)
    
    to_date(x.invoice_date.raw)

    # data = {
    #     "invoice_number": read(x.invoice_number, "invoice_number", required=True),
    #     "invoice_date": read(x.invoice_date, "invoice_date", to_date, True),
    #     "vendor_name": read(x.vendor_name, "vendor_name", required=True),
    #     "vendor_tax_id": read(x.vendor_tax_id, "vendor_tax_id"),
    #     "currency": read(currency, "currency", to_currency, True),
    #     "subtotal": read(x.subtotal, "subtotal", to_amount, True),
    #     "discount": abs(discount) if discount is not None else None,
    #     "shipping": read(x.shipping, "shipping", to_amount),
    #     "rounding": read(x.rounding, "rounding", to_amount),
    #     "total": read(x.total, "total", to_amount, True),
    # }




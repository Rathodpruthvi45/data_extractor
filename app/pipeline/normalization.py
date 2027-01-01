import re
from datetime import datetime, date
from decimal import Decimal

from app.document_types.invoice.schema import Found, Invoice, InvoiceExtraction
from app.domain.result import Issue

DATE_FORMATS = (
    "%Y-%m-%d",  # 2012-03-06
    "%d-%m-%Y",  # 06-03-2012
    "%d/%m/%Y",  # 06/03/2012
    "%b %d %Y",  # Mar 06 2012
    "%b %d, %Y",  # Mar 06, 2012
    "%B %d %Y",  # March 06 2012
    "%B %d, %Y",  # March 06, 2012
    "%d %b %Y",  # 06 Mar 2012
    "%d %B %Y",  # 06 March 2012
    "%d-%b-%Y",  # 06-Mar-2012
)

CURRENCIES = {"$": "USD", "USD": "USD", "₹": "INR", "RS": "INR", "INR": "INR"}


def to_amount(raw: str) -> Decimal:
    text = re.sub(r"(?i)rs\.?|inr|usd|[₹$\s]", "", raw)
    if not re.fullmatch(r"-?(\d+|\d{1,3}(,\d{2,3})*,\d{3})(\.\d+)?", text):
        raise ValueError(f"cannot read amount: {raw!r}")
    return Decimal(text.replace(",", ""))


def to_currency(raw: str) -> str:
    code = CURRENCIES.get(raw.strip().rstrip(".").upper())
    if code is None:
        raise ValueError(f"unknown currency: {raw!r}")
    return code


def to_invoice_number(raw: str) -> str:
    return raw.strip().lstrip("#").strip()


def to_date(raw: str | None) -> date | None:
    if not raw or not raw.strip():
        return None

    cleaned = raw.strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(cleaned, fmt).date()
        except ValueError:
            continue

    raise ValueError(f"unknown or ambiguous date: {raw!r}")


def is_empty(raw: str | None) -> bool:
    return raw is None or raw.strip().lower() in ("", "none", "null", "n/a")


def normalize(x: InvoiceExtraction):
    issues: list[Issue] = []

    def read(found: Found, field: str, convert=str.strip, required=False):
        if is_empty(found.raw):
            if required:
                issues.append(
                    Issue(code="MISSING", field=field, message=f"{field} is missing")
                )
            return None

        try:
            return convert(found.raw)
        except ValueError as e:
            issues.append(Issue(code="UNREADABLE", field=field, message=str(e)))
            return None

    def clean(data: dict):
        return {k: v for k, v in data.items() if v is not None}

    currency = x.currency
    symbol = re.search(r"[$₹]", f"{currency.raw} {x.total.raw}")

    if symbol:
        currency = Found(
            raw=symbol.group(), evidence=x.total.evidence, page=x.total.page
        )

    discount = read(x.discount, "discount", to_amount)

    data = {
        "invoice_number": read(
            x.invoice_number, "invoice_number", to_invoice_number, True
        ),
        "invoice_date": read(x.invoice_date, "invoice_date", to_date, True),
        "vendor_name": read(x.vendor_name, "vendor_name", required=True),
        "vendor_tax_id": read(x.vendor_tax_id, "vendor_tax_id"),
        "currency": read(currency, "currency", to_currency, True),
        "subtotal": read(x.subtotal, "subtotal", to_amount, True),
        "discount": abs(discount) if discount is not None else None,
        "shipping": read(x.shipping, "shipping", to_amount),
        "rounding": read(x.rounding, "rounding", to_amount),
        "total": read(x.total, "total", to_amount, True),
    }

    taxes = [
        clean(
            {
                "name": read(t.name, "tax_name", required=True),
                "amount": read(t.amount, "tax.amount", to_amount, True),
            }
        )
        for t in x.taxes
    ]

    items = [
        clean(
            {
                "description": read(i.description, "item.description", required=True),
                "quantity": read(i.quantity, "item.quantity", to_amount),
                "unit_price": read(i.unit_price, "item.unit_price", to_amount),
                "amount": read(i.amount, "item.amount", to_amount, True),
            }
        )
        for i in x.line_items
    ]

    if issues:
        return None, issues

    return Invoice(**clean(data), taxes=taxes, line_items=items), []

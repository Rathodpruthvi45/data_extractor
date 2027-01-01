from datetime import date
from decimal import Decimal

from app.document_types.invoice.schema import Invoice
from app.domain.result import Issue

TOLERANCE = Decimal("0.01")


def differs(a: Decimal, b: Decimal):
    return abs(a - b) > TOLERANCE


def validate(inv: Invoice) -> list[Issue]:
    issues: list[Issue] = []

    def add(code: str, field: str, message: str):
        issues.append(Issue(code=code, field=field, message=message))

    tax = sum((t.amount for t in inv.taxes), Decimal("0"))
    expected = inv.subtotal - inv.discount + inv.shipping + tax + inv.rounding

    if differs(expected, inv.total):
        add("TOTAL_MISMATCH", "total", f"expected {expected}")

    if not inv.line_items:
        add("NO_LINE_ITEMS", "line_items", "no line items found")

    else:
        lines = sum((i.amount for i in inv.line_items), Decimal("0"))

        if differs(lines, inv.subtotal):
            add(
                "SUBTOTAL_MISMATCH",
                "subtotal",
                f"lines give {lines}, found {inv.subtotal}",
            )

    for n, item in enumerate(inv.line_items, start=1):
        if item.quantity is not None and item.unit_price is not None:
            allowed = max(TOLERANCE, abs(item.quantity) * Decimal("0.005"))
            if abs(item.quantity * item.unit_price - item.amount) > allowed:
                add(
                    "LINE_MISMATCH",
                    f"line_items[{n}]",
                    "quantity x unit price does not match amount",
                )

    if inv.invoice_date > date.today():
        add("FUTURE_DATE", "invoice_date", "date is in the future")
    if inv.total <= 0:
        add("NON_POSITIVE_TOTAL", "total", "check if this is a credit note")

    return issues

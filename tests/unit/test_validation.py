from app.document_types.invoice.schema import Invoice, LineItem
from app.pipeline.validation import validate


def make_invoice(total: str) -> Invoice:
    return Invoice(
        invoice_number="36258",
        invoice_date="2012-03-06",
        vendor_name="SuperStore",
        currency="USD",
        subtotal="48.71",
        discount="9.74",
        shipping="11.13",
        taxes=[],
        total=total,
        line_items=[
            LineItem(
                description="Chair", quantity="1", unit_price="48.71", amount="48.71"
            )
        ],
    )


def test_correct_invoice():
    assert validate(make_invoice("50.10")) == []


def test_wrong_total():
    codes = [i.code for i in validate(make_invoice("48.71"))]
    assert codes == ["TOTAL_MISMATCH"]

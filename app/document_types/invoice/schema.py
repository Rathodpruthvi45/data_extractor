from datetime import date
from decimal import Decimal
from pydantic import BaseModel


class Found(BaseModel):
    raw: str | None
    evidence: str | None
    page: str | None


class RawTax(BaseModel):
    name: Found
    amount: Found


class RawLineItem(BaseModel):
    description: Found
    quantity: Found
    unit_price: Found
    amount: Found


class InvoiceExtraction(BaseModel):
    invoice_number: Found
    invoice_date: Found
    vendor_name: Found
    vendor_tax_id: Found
    currency: Found
    subtotal: Found
    discount: Found
    shipping: Found
    rounding: Found
    taxes: list[RawTax]
    total: Found
    line_items: list[RawLineItem]


class TaxLine(BaseModel):
    name: str
    amount: Decimal


class LineItem(BaseModel):
    description: str
    quantity: Decimal | None = None
    unit_price: Decimal | None = None
    amount: Decimal


class Invoice(BaseModel):
    invoice_number: str | None
    invoice_date: date | None
    vendor_name: str | None
    vendor_tax_id: str | None = None
    currency: str
    subtotal: Decimal
    discount: Decimal = Decimal("0")
    shipping: Decimal = Decimal("0")
    rounding: Decimal = Decimal("0")
    taxes: list[TaxLine]
    total: Decimal
    line_items: list[LineItem]

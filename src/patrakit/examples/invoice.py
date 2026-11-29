"""Invoice example — PDF and Excel with synthetic data.

This is a layout example. It does not claim to meet the tax or legal
invoice rules of any country.

Run:
    python invoice.py
"""

from decimal import Decimal

from patrakit import Report, Heading, Text, KPIRow, Table

line_items = [
    {"description": "Web application development", "hours": Decimal("120"), "rate": Decimal("150.00"), "amount": Decimal("18000.00")},
    {"description": "Database design and setup", "hours": Decimal("40"), "rate": Decimal("150.00"), "amount": Decimal("6000.00")},
    {"description": "API integration", "hours": Decimal("60"), "rate": Decimal("150.00"), "amount": Decimal("9000.00")},
    {"description": "Testing and QA", "hours": Decimal("30"), "rate": Decimal("125.00"), "amount": Decimal("3750.00")},
]

subtotal = sum(item["amount"] for item in line_items)
sample_tax = (subtotal * Decimal("0.18")).quantize(Decimal("0.01"))
total = subtotal + sample_tax

report = Report(
    title="Invoice #2024-0042",
    subtitle="Synthetic demo data — layout example",
    theme="classic",
    blocks=[
        Heading("From"),
        Text("Acme Software Pvt Ltd (fictional)\n123 Demo Street, Bengaluru 560001"),
        Heading("To"),
        Text("Example Corp (fictional)\n456 Sample Avenue, Mumbai 400001"),
        Heading("Line items"),
        Table(
            line_items,
            formats={
                "rate": "currency:USD",
                "amount": "currency:USD",
                "hours": "number:0",
            },
        ),
        Heading("Summary"),
        KPIRow({
            "Subtotal": f"${subtotal:,.2f}",
            "Sample tax (18%)": f"${sample_tax:,.2f}",
            "Total": f"${total:,.2f}",
        }),
        Text("Payment terms: Net 30 days. This is a fictional invoice for demonstration purposes."),
    ],
)

assert subtotal == sum(item["amount"] for item in line_items), "Subtotal does not match"
assert total == subtotal + sample_tax, "Total does not match"

for ext in ("pdf", "xlsx"):
    result = report.save(f"invoice.{ext}")
    print(result.path)
    for w in result.warnings:
        print(f"  {w.code}: {w.message}")

# Generate an invoice PDF and Excel file in Python

## The problem

You need to generate invoices programmatically — PDF for sending to clients
and Excel for your accounting records. Each invoice has line items, calculated
totals, and consistent formatting.

patrakit creates both files from one report definition. You bring the data,
patrakit handles the layout.

## Install

```bash
pip install patrakit
```

## Complete example

This is a layout example. It does not claim to meet the tax or legal
invoice rules of any country.

```python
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
            formats={"rate": "currency:USD", "amount": "currency:USD", "hours": "number:0"},
        ),
        Heading("Summary"),
        KPIRow({
            "Subtotal": f"${subtotal:,.2f}",
            "Sample tax (18%)": f"${sample_tax:,.2f}",
            "Total": f"${total:,.2f}",
        }),
    ],
)

for ext in ("pdf", "xlsx"):
    result = report.save(f"invoice.{ext}")
    print(result.path)
```

## Use your own data

Replace the `line_items` list with your real invoice data. Use `Decimal` for
monetary values to avoid floating-point rounding issues. patrakit rounds
displayed currency values half-up.

## Common errors

- **Totals don't match**: Calculate totals from your data, don't hardcode them. The example asserts this.
- **NaN or infinity**: patrakit rejects these with a clear error. Check your calculations.

## Limits

- patrakit formats values but does not convert currencies or calculate totals.
- Excel output has typed cells with number formats but no generated formulas.
- This is a layout example, not a legal invoice template.

## Links

- [Full example source](https://github.com/bengalaiswaraj-sketch/patrakit/blob/main/src/patrakit/examples/invoice.py)
- [patrakit documentation](https://github.com/bengalaiswaraj-sketch/patrakit)

---

patrakit Pro (planned, not on sale) will add premium designs and templates.
[Learn more](https://github.com/bengalaiswaraj-sketch/patrakit/blob/main/docs/pro.md).

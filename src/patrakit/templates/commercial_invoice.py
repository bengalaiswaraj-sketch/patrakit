"""Commercial Invoice — PDF and Excel with synthetic data.

A standard commercial invoice with company details, line items,
unit pricing, tax calculation, and payment terms.

This is a layout example. It does not claim to meet the tax or legal
invoice rules of any country.

Run:
    python commercial_invoice.py
"""

from decimal import Decimal

from patrakit import Report, Heading, Text, KPIRow, Table

# --- Synthetic invoice data ---

company_name = "Your Company Inc."
company_address = "1234 Company St,\nCompany Town, ST 12345"

customer_name = "Customer Name"
customer_address = "1234 Customer St,\nCustomer Town, ST 12345"

invoice_number = "0000007"
invoice_date = "10-02-2023"
due_date = "10-16-2023"

line_items = [
    {"qty": 2, "description": "Laptop Model ABC", "unit_price": Decimal("600.00"), "amount": Decimal("1200.00")},
    {"qty": 1, "description": "Smartphone Model XYZ", "unit_price": Decimal("500.00"), "amount": Decimal("500.00")},
    {"qty": 3, "description": "USB Cable", "unit_price": Decimal("10.00"), "amount": Decimal("30.00")},
    {"qty": 5, "description": "Headphones Model GHJ", "unit_price": Decimal("50.00"), "amount": Decimal("250.00")},
]

subtotal = sum(item["amount"] for item in line_items)
tax_rate = Decimal("0.05")
sales_tax = (subtotal * tax_rate).quantize(Decimal("0.01"))
total = subtotal + sales_tax

# --- Build report ---

report = Report(
    title="Commercial Invoice",
    subtitle="Synthetic demo data — layout example",
    theme="classic",
    blocks=[
        # Company details
        Heading("From"),
        Text(f"{company_name}\n{company_address}"),

        # Customer details
        Heading("Bill To"),
        Text(f"{customer_name}\n{customer_address}"),

        # Invoice details
        Heading("Invoice details"),
        KPIRow({
            "Invoice #": invoice_number,
            "Invoice date": invoice_date,
            "Due date": due_date,
        }),

        # Line items
        Heading("Items"),
        Table(
            line_items,
            formats={
                "qty": "integer",
                "unit_price": "currency:USD",
                "amount": "currency:USD",
            },
        ),

        # Totals
        Heading("Summary"),
        KPIRow({
            "Subtotal": f"${subtotal:,.2f}",
            "Sales Tax (5%)": f"${sales_tax:,.2f}",
            "Total (USD)": f"${total:,.2f}",
        }),

        # Terms
        Heading("Terms and Conditions"),
        Text(
            "Payment is due in 14 days.\n"
            "Please make checks payable to: Your Company Inc.\n\n"
            "This is a fictional invoice for demonstration purposes."
        ),
    ],
)

assert subtotal == sum(item["amount"] for item in line_items), "Subtotal mismatch"
assert total == subtotal + sales_tax, "Total mismatch"

for ext in ("pdf", "xlsx"):
    result = report.save(f"commercial_invoice.{ext}")
    print(result.path)
    for w in result.warnings:
        print(f"  {w.code}: {w.message}")

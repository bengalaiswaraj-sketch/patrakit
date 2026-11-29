"""Gallery snippet for PDF output."""

from patrakit import Report, KPIRow, Chart

sales = [
    {"region": "North", "revenue": 1250000},
    {"region": "South", "revenue": 980000},
]
Report(
    title="Sales Review",
    blocks=[
        KPIRow({"Revenue": "$2.23M"}),
        Chart.bar(sales, x="region", y="revenue"),
    ],
).save("sales.pdf")

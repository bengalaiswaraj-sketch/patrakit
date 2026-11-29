# Create a SaaS monthly review in PowerPoint and PDF with Python

## The problem

Every month you need to show your team the key SaaS metrics: MRR, customer
growth, churn, and what comes next. Building these slides by hand takes time
and the numbers often go stale before the meeting.

patrakit lets you write one Python script that pulls in your data and produces
both a PowerPoint deck and a PDF, ready to share.

## Install

```bash
pip install patrakit
```

## Complete example

```python
from patrakit import Report, Heading, Text, BulletList, KPIRow, Table, Chart

mrr_data = [
    {"month": "Jul", "mrr": 38000},
    {"month": "Aug", "mrr": 39500},
    {"month": "Sep", "mrr": 41000},
    {"month": "Oct", "mrr": 44500},
    {"month": "Nov", "mrr": 47200},
    {"month": "Dec", "mrr": 49800},
]

customer_data = [
    {"month": "Jul", "new": 12, "churned": 3},
    {"month": "Aug", "new": 15, "churned": 4},
    {"month": "Sep", "new": 18, "churned": 2},
    {"month": "Oct", "new": 22, "churned": 5},
    {"month": "Nov", "mrr": 20, "churned": 3},
    {"month": "Dec", "new": 25, "churned": 4},
]

report = Report(
    title="SaaS Monthly Review — December",
    subtitle="Synthetic demo data",
    theme="modern",
    blocks=[
        Heading("Key metrics"),
        KPIRow({
            "MRR": "$49.8K",
            "New customers": "25",
            "Churned": "4",
            "Net growth": "+21",
        }),
        Heading("MRR trend"),
        Chart.line(
            mrr_data,
            x="month",
            y="mrr",
            title="Monthly Recurring Revenue",
            alt_text="Line chart showing MRR growth from $38K to $49.8K over six months",
        ),
        Heading("New vs churned customers"),
        Chart.bar(
            customer_data,
            x="month",
            y=["new", "churned"],
            title="Customer movement",
            alt_text="Bar chart comparing new and churned customers per month",
        ),
        Heading("Risks"),
        BulletList([
            "Enterprise deal pipeline is thin for Q1",
            "Support response time increased to 18 hours",
        ]),
        Heading("Next actions"),
        BulletList([
            "Launch outbound campaign targeting mid-market",
            "Hire two support engineers by end of January",
        ]),
    ],
)

for ext in ("pptx", "pdf"):
    result = report.save(f"saas_monthly_review.{ext}")
    print(result.path)
    for w in result.warnings:
        print(f"  {w.code}: {w.message}")
```

## Use your own data

Replace the `mrr_data` and `customer_data` lists with your actual numbers.
You can load them from a database, CSV, or API — patrakit just needs a list
of dictionaries (or a pandas DataFrame with the pandas extra).

## Common errors

- **"Unknown output format"**: Check the file extension. Supported: `.docx`, `.pdf`, `.pptx`, `.xlsx`.
- **"Font not found"**: The font is not installed. Use `Fonts.office_safe()` or add a `font_dirs` path.
- **Chart shows no data**: Make sure `x` and `y` match the keys in your data dictionaries.

## Limits

- PowerPoint charts are native and editable, but complex formatting may not carry over.
- Each level 1 heading starts a new slide. Long content continues on additional slides.
- Charts in Word are images, not editable chart objects.

## Links

- [Full example source](https://github.com/bengalaiswaraj-sketch/patrakit/blob/main/src/patrakit/examples/saas_monthly_review.py)
- [patrakit documentation](https://github.com/bengalaiswaraj-sketch/patrakit)

---

patrakit Pro (planned, not on sale) will add premium designs, templates, and an
AI layout planner. [Learn more](https://github.com/bengalaiswaraj-sketch/patrakit/blob/main/docs/pro.md).

"""SaaS monthly review — PowerPoint and PDF with synthetic data.

Run:
    python saas_monthly_review.py
"""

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
    {"month": "Nov", "new": 20, "churned": 3},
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
            "Two key engineers leaving in January",
        ]),
        Heading("Next actions"),
        BulletList([
            "Launch outbound campaign targeting mid-market",
            "Hire two support engineers by end of January",
            "Ship the dashboard feature to reduce support load",
        ]),
    ],
)

for ext in ("pptx", "pdf"):
    result = report.save(f"saas_monthly_review.{ext}")
    print(result.path)
    for w in result.warnings:
        print(f"  {w.code}: {w.message}")

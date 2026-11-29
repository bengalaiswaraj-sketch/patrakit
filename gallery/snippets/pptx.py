"""Gallery snippet for PowerPoint output."""

from patrakit import Report, Heading, Chart

mrr = [
    {"month": "Sep", "mrr": 41000},
    {"month": "Oct", "mrr": 44500},
    {"month": "Nov", "mrr": 47200},
]
Report(
    title="SaaS Monthly Review",
    blocks=[
        Heading("MRR trend"),
        Chart.line(mrr, x="month", y="mrr"),
    ],
).save("saas.pptx")

"""Gallery snippet for Excel output."""

from patrakit import Report, Heading, Table

runs = [
    {"model": "model-a", "pass_rate": 0.91},
    {"model": "model-b", "pass_rate": 0.87},
]
Report(
    title="Evaluation Results",
    blocks=[
        Heading("Pass rate"),
        Table(runs, formats={"pass_rate": "percent:1"}),
    ],
).save("evals.xlsx")

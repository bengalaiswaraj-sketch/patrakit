# Turn LLM evaluation results into a PDF and Excel report in Python

## The problem

You have run evaluations on two or more AI models and have pass rates, latency,
cost, and failure breakdowns. You need a shareable report — PDF for stakeholders,
Excel for the team to dig into the numbers.

patrakit takes your evaluation data and produces both formats from one definition.

## Install

```bash
pip install patrakit
```

## Complete example

The model names and scores below are made up. They do not represent real model
performance.

```python
from patrakit import Report, Heading, Text, KPIRow, Table, Chart

eval_results = [
    {"model": "model-a", "pass_rate": 0.91, "avg_latency_ms": 320, "cost_per_1k": 0.45, "failures": 18},
    {"model": "model-b", "pass_rate": 0.87, "avg_latency_ms": 180, "cost_per_1k": 0.12, "failures": 26},
]

failure_types = [
    {"type": "Format error", "model_a": 8, "model_b": 12},
    {"type": "Wrong answer", "model_a": 5, "model_b": 7},
    {"type": "Timeout", "model_a": 3, "model_b": 4},
    {"type": "Refusal", "model_a": 2, "model_b": 3},
]

report = Report(
    title="AI Model Evaluation Report",
    subtitle="Synthetic data — model names and scores are made up",
    blocks=[
        Heading("Summary"),
        Text("Two models were evaluated on a synthetic benchmark of 200 prompts."),
        KPIRow({"Models tested": "2", "Total prompts": "200", "Best pass rate": "91%"}),
        Heading("Results comparison"),
        Table(
            eval_results,
            formats={
                "pass_rate": "percent:1",
                "avg_latency_ms": "integer",
                "cost_per_1k": "currency:USD",
                "failures": "integer",
            },
        ),
        Heading("Pass rate comparison"),
        Chart.bar(
            eval_results,
            x="model",
            y="pass_rate",
            title="Pass rate by model",
            alt_text="Bar chart comparing pass rates",
        ),
        Heading("Failure type breakdown"),
        Chart.bar(
            failure_types,
            x="type",
            y=["model_a", "model_b"],
            title="Failures by type and model",
            alt_text="Grouped bar chart of failure types",
        ),
    ],
)

for ext in ("pdf", "xlsx"):
    result = report.save(f"ai_evaluation_report.{ext}")
    print(result.path)
```

## Use your own data

Replace the `eval_results` and `failure_types` lists with your actual evaluation
results. You can load them from JSON, CSV, or your evaluation framework's output.

## Common errors

- **Chart values mismatch**: Each series must have one value per category. Check your data length.
- **Percent formatting**: Pass the raw ratio (0.91), not the percentage (91). `percent:1` multiplies by 100.

## Limits

- Excel charts are native and editable, but formatting options are simpler than a full spreadsheet application.
- Tables in PDF are limited by page width. Very wide tables may overflow.

## Links

- [Full example source](https://github.com/bengalaiswaraj-sketch/patrakit/blob/main/src/patrakit/examples/ai_evaluation_report.py)
- [patrakit documentation](https://github.com/bengalaiswaraj-sketch/patrakit)

---

patrakit Pro (planned, not on sale) will add premium designs and advanced PDF layouts.
[Learn more](https://github.com/bengalaiswaraj-sketch/patrakit/blob/main/docs/pro.md).

"""AI evaluation report — PDF and Excel with synthetic data.

The model names and scores are made up. They do not represent
real model performance.

Run:
    python ai_evaluation_report.py
"""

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
    theme="modern",
    blocks=[
        Heading("Summary"),
        Text(
            "Two models were evaluated on a synthetic benchmark of 200 prompts. "
            "These are made-up results for demonstration purposes."
        ),
        KPIRow({
            "Models tested": "2",
            "Total prompts": "200",
            "Best pass rate": "91%",
        }),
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
            alt_text="Bar chart comparing pass rates: model-a 91%, model-b 87%",
        ),
        Heading("Failure type breakdown"),
        Chart.bar(
            failure_types,
            x="type",
            y=["model_a", "model_b"],
            title="Failures by type and model",
            alt_text="Grouped bar chart showing failure types for each model",
        ),
        Heading("Failure details"),
        Table(failure_types, formats={"model_a": "integer", "model_b": "integer"}),
    ],
)

for ext in ("pdf", "xlsx"):
    result = report.save(f"ai_evaluation_report.{ext}")
    print(result.path)
    for w in result.warnings:
        print(f"  {w.code}: {w.message}")

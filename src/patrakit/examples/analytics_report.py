"""Analytics report with pandas — Word and PDF with synthetic data.

Requires the pandas extra:
    pip install "patrakit[pandas]"

Run:
    python analytics_report.py
"""

try:
    import pandas as pd
except ImportError:
    raise SystemExit("This example needs pandas: pip install 'patrakit[pandas]'")

from patrakit import Report, Heading, Text, KPIRow, Table, Chart

data = pd.DataFrame({
    "channel": ["Organic", "Organic", "Paid", "Paid", "Referral", "Referral",
                 "Direct", "Direct", "Social", "Social"],
    "month": ["Nov", "Dec", "Nov", "Dec", "Nov", "Dec",
              "Nov", "Dec", "Nov", "Dec"],
    "sessions": [45000, 48200, 32000, 35100, 12000, 13400, 8000, 8600, 6000, 7200],
    "conversions": [2250, 2650, 1920, 2106, 840, 938, 320, 344, 180, 216],
    "revenue": [112500, 132500, 96000, 105300, 42000, 46900, 16000, 17200, 9000, 10800],
})

dec = data[data["month"] == "Dec"]
total_sessions = dec["sessions"].sum()
total_conversions = dec["conversions"].sum()
total_revenue = dec["revenue"].sum()
conv_rate = total_conversions / total_sessions

channel_summary = dec.groupby("channel").agg(
    sessions=("sessions", "sum"),
    conversions=("conversions", "sum"),
    revenue=("revenue", "sum"),
).reset_index()
channel_summary["conv_rate"] = channel_summary["conversions"] / channel_summary["sessions"]

report = Report(
    title="Marketing Analytics — December",
    subtitle="Synthetic demo data",
    theme="modern",
    blocks=[
        Heading("Summary"),
        Text("December showed growth across all channels compared to November."),
        KPIRow({
            "Sessions": f"{total_sessions:,}",
            "Conversions": f"{total_conversions:,}",
            "Revenue": f"${total_revenue:,.0f}",
            "Conv rate": f"{conv_rate:.1%}",
        }),
        Heading("Revenue by channel"),
        Chart.bar(
            channel_summary.to_dict("records"),
            x="channel",
            y="revenue",
            title="December revenue by channel",
            alt_text="Bar chart showing revenue by marketing channel in December",
        ),
        Heading("Conversion rate by channel"),
        Chart.bar(
            channel_summary.to_dict("records"),
            x="channel",
            y="conv_rate",
            title="Conversion rate by channel",
            alt_text="Bar chart showing conversion rates by channel",
        ),
        Heading("Channel breakdown"),
        Table(
            channel_summary,
            formats={
                "sessions": "integer",
                "conversions": "integer",
                "revenue": "currency:USD",
                "conv_rate": "percent:1",
            },
        ),
    ],
)

for ext in ("docx", "pdf"):
    result = report.save(f"analytics_report.{ext}")
    print(result.path)
    for w in result.warnings:
        print(f"  {w.code}: {w.message}")

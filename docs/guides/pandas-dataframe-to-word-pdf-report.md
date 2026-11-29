# Pandas DataFrame to a Word and PDF report

## The problem

You have analysis results in pandas DataFrames — grouped metrics, calculated
KPIs, charts — and you need to send them as a formatted document, not a
Jupyter notebook or CSV.

patrakit accepts DataFrames directly, so you can go from analysis to Word
or PDF in a few lines.

## Install

```bash
pip install "patrakit[pandas]"
```

## Complete example

```python
import pandas as pd
from patrakit import Report, Heading, Text, KPIRow, Table, Chart

data = pd.DataFrame({
    "channel": ["Organic", "Organic", "Paid", "Paid", "Referral", "Referral"],
    "month": ["Nov", "Dec", "Nov", "Dec", "Nov", "Dec"],
    "sessions": [45000, 48200, 32000, 35100, 12000, 13400],
    "conversions": [2250, 2650, 1920, 2106, 840, 938],
    "revenue": [112500, 132500, 96000, 105300, 42000, 46900],
})

dec = data[data["month"] == "Dec"]
total_revenue = dec["revenue"].sum()

channel_summary = dec.groupby("channel").agg(
    sessions=("sessions", "sum"),
    revenue=("revenue", "sum"),
).reset_index()

report = Report(
    title="Marketing Analytics — December",
    subtitle="Synthetic demo data",
    blocks=[
        Heading("Summary"),
        Text("December showed growth across all channels."),
        KPIRow({"Total revenue": f"${total_revenue:,.0f}"}),
        Heading("Revenue by channel"),
        Chart.bar(
            channel_summary.to_dict("records"),
            x="channel",
            y="revenue",
            title="December revenue by channel",
            alt_text="Bar chart of revenue by channel",
        ),
        Heading("Channel breakdown"),
        Table(channel_summary, formats={"sessions": "integer", "revenue": "currency:USD"}),
    ],
)

for ext in ("docx", "pdf"):
    result = report.save(f"analytics_report.{ext}")
    print(result.path)
```

## Use your own data

Replace the sample DataFrame with your own data. `Table` and `Chart` accept
either a list of dictionaries or a pandas DataFrame.

## Common errors

- **ImportError for pandas**: Install with `pip install "patrakit[pandas]"`.
- **NaN values**: patrakit treats NaN as a missing value (empty cell). Use `fillna()` if you need a default.

## Limits

- patrakit does not import pandas unless the input requires it.
- Large DataFrames (1000+ rows) render into tables but may not display well in Word. Consider summarising first.

## Links

- [Full example source](https://github.com/bengalaiswaraj-sketch/patrakit/blob/main/src/patrakit/examples/analytics_report.py)
- [patrakit documentation](https://github.com/bengalaiswaraj-sketch/patrakit)

---

patrakit Pro (planned, not on sale) will add premium designs and advanced layouts.
[Learn more](https://github.com/bengalaiswaraj-sketch/patrakit/blob/main/docs/pro.md).

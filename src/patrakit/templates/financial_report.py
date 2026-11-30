"""Six Years Financial Report — PDF and Excel with synthetic data.

A multi-year financial summary with profit/loss, balance sheet,
financial ratios, liquidity, activity, and investment ratios.
Inspired by annual report at-a-glance layouts.

This is a layout example with synthetic data. It does not represent
any real company.

Run:
    python financial_report.py
"""

from patrakit import Report, Heading, Text, Table, KPIRow, Chart, Break

# --- Synthetic financial data (Rupees in million) ---

profit_loss = [
    {"description": "Net sales", "2024_25": 307663, "2023_24": 308842, "2022_23": 298805, "2021_22": 251876, "2020_21": 139625, "2019_20": 125613},
    {"description": "Cost of sales", "2024_25": 313897, "2023_24": 316610, "2022_23": 285608, "2021_22": 228081, "2020_21": 135700, "2019_20": 136731},
    {"description": "Purchases", "2024_25": 274929, "2023_24": 300809, "2022_23": 274064, "2021_22": 240750, "2020_21": 140357, "2019_20": 111935},
    {"description": "Gross (loss) / profit", "2024_25": -6234, "2023_24": -7768, "2022_23": 13197, "2021_22": 23795, "2020_21": 3925, "2019_20": -11118},
    {"description": "Operating (loss) / profit", "2024_25": -7696, "2023_24": -9346, "2022_23": 11122, "2021_22": 20878, "2020_21": 2341, "2019_20": -12350},
    {"description": "(Loss) / profit before tax", "2024_25": -18028, "2023_24": -18656, "2022_23": -5123, "2021_22": 11810, "2020_21": 1400, "2019_20": -14863},
    {"description": "(Loss) / profit after tax", "2024_25": -14867, "2023_24": -15790, "2022_23": -4463, "2021_22": 9079, "2020_21": 1770, "2019_20": -4064},
]

balance_sheet = [
    {"description": "Share Capital", "2024_25": 800, "2023_24": 800, "2022_23": 800, "2021_22": 800, "2020_21": 800, "2019_20": 800},
    {"description": "Reserves", "2024_25": 3382, "2023_24": 18417, "2022_23": 33799, "2021_22": 39019, "2020_21": 30788, "2019_20": 29037},
    {"description": "Shareholder equity", "2024_25": 50316, "2023_24": 19217, "2022_23": 34599, "2021_22": 39819, "2020_21": 31588, "2019_20": 29837},
    {"description": "Fixed Assets", "2024_25": 67882, "2023_24": 23560, "2022_23": 25599, "2021_22": 28349, "2020_21": 31228, "2019_20": 34218},
    {"description": "Current Assets", "2024_25": 64954, "2023_24": 67859, "2022_23": 78788, "2021_22": 69591, "2020_21": 36192, "2019_20": 21346},
    {"description": "Current Liabilities", "2024_25": 87060, "2023_24": 83264, "2022_23": 76445, "2021_22": 61869, "2020_21": 42920, "2019_20": 32983},
]

financial_ratios = [
    {"ratio": "Gross (loss) / profit", "unit": "%", "2024_25": -2.03, "2023_24": -2.52, "2022_23": 4.42, "2021_22": 9.45, "2020_21": 2.81, "2019_20": -8.85},
    {"ratio": "Net (loss) / profit to sales", "unit": "%", "2024_25": -4.83, "2023_24": -5.11, "2022_23": -1.49, "2021_22": 3.60, "2020_21": 1.27, "2019_20": -3.24},
    {"ratio": "EBITDA Margin to sales", "unit": "%", "2024_25": -2.01, "2023_24": -1.95, "2022_23": 1.56, "2021_22": 7.21, "2020_21": 4.61, "2019_20": -7.20},
    {"ratio": "Return on Equity", "unit": "%", "2024_25": -29.55, "2023_24": -82.17, "2022_23": -12.90, "2021_22": 22.80, "2020_21": 5.60, "2019_20": -13.62},
    {"ratio": "Return on Capital Employed", "unit": "%", "2024_25": -42.76, "2023_24": -58.68, "2022_23": -11.99, "2021_22": 25.43, "2020_21": 5.76, "2019_20": -12.76},
]

liquidity_ratios = [
    {"ratio": "Current Ratio", "unit": "Times", "2024_25": 0.75, "2023_24": 0.81, "2022_23": 1.03, "2021_22": 1.12, "2020_21": 0.84, "2019_20": 0.65},
    {"ratio": "Quick / Acid test ratio", "unit": "Times", "2024_25": 0.41, "2023_24": 0.22, "2022_23": 0.40, "2021_22": 0.39, "2020_21": 0.34, "2019_20": 0.29},
    {"ratio": "Cash to Current Liabilities", "unit": "Times", "2024_25": 0.01, "2023_24": 0.01, "2022_23": 0.01, "2021_22": 0.01, "2020_21": 0.01, "2019_20": 0.02},
]

revenue_trend = [
    {"year": "2019-20", "net_sales": 125613},
    {"year": "2020-21", "net_sales": 139625},
    {"year": "2021-22", "net_sales": 251876},
    {"year": "2022-23", "net_sales": 298805},
    {"year": "2023-24", "net_sales": 308842},
    {"year": "2024-25", "net_sales": 307663},
]

profit_trend = [
    {"year": "2019-20", "profit_after_tax": -4064},
    {"year": "2020-21", "profit_after_tax": 1770},
    {"year": "2021-22", "profit_after_tax": 9079},
    {"year": "2022-23", "profit_after_tax": -4463},
    {"year": "2023-24", "profit_after_tax": -15790},
    {"year": "2024-25", "profit_after_tax": -14867},
]

# --- Build report ---

report = Report(
    title="Six Years at a Glance",
    subtitle="Synthetic demo data — Rupees in million",
    theme="classic",
    blocks=[
        # Profit & Loss
        Heading("Statement of Profit or Loss"),
        Table(
            profit_loss,
            formats={
                "2024_25": "integer",
                "2023_24": "integer",
                "2022_23": "integer",
                "2021_22": "integer",
                "2020_21": "integer",
                "2019_20": "integer",
            },
        ),

        Heading("Revenue trend"),
        Chart.line(
            revenue_trend,
            x="year",
            y="net_sales",
            title="Net sales (Rs. million)",
            alt_text="Line chart showing net sales trend over six years",
        ),

        Break(),

        # Balance Sheet
        Heading("Statement of Financial Position"),
        Table(
            balance_sheet,
            formats={
                "2024_25": "integer",
                "2023_24": "integer",
                "2022_23": "integer",
                "2021_22": "integer",
                "2020_21": "integer",
                "2019_20": "integer",
            },
        ),

        # Financial Ratios
        Heading("Financial Ratios"),
        Table(
            financial_ratios,
            formats={
                "2024_25": "number:2",
                "2023_24": "number:2",
                "2022_23": "number:2",
                "2021_22": "number:2",
                "2020_21": "number:2",
                "2019_20": "number:2",
            },
        ),

        # Liquidity Ratios
        Heading("Liquidity Ratios"),
        Table(
            liquidity_ratios,
            formats={
                "2024_25": "number:2",
                "2023_24": "number:2",
                "2022_23": "number:2",
                "2021_22": "number:2",
                "2020_21": "number:2",
                "2019_20": "number:2",
            },
        ),

        Heading("Profit / (Loss) after tax trend"),
        Chart.bar(
            profit_trend,
            x="year",
            y="profit_after_tax",
            title="Profit / (Loss) after tax (Rs. million)",
            alt_text="Bar chart showing profit after tax trend over six years",
        ),
    ],
)

for ext in ("pdf", "xlsx"):
    result = report.save(f"financial_report.{ext}")
    print(result.path)
    for w in result.warnings:
        print(f"  {w.code}: {w.message}")

"""Annual Sales Report — PDF and PowerPoint with synthetic data.

A sales performance report with overall KPIs, quarterly breakdown,
regional analysis, and top-performing sales personnel.

Run:
    python annual_sales_report.py
"""

from patrakit import Report, Heading, Text, KPIRow, Table, Chart, Break

# --- Synthetic sales data ---

quarterly_data = [
    {"quarter": "Q1", "revenue": "$1,200,000", "units_sold": 120, "target_achieved": "90%", "growth": "8%"},
    {"quarter": "Q2", "revenue": "$1,350,000", "units_sold": 135, "target_achieved": "92%", "growth": "10%"},
    {"quarter": "Q3", "revenue": "$1,400,000", "units_sold": 140, "target_achieved": "95%", "growth": "12%"},
    {"quarter": "Q4", "revenue": "$1,500,000", "units_sold": 155, "target_achieved": "100%", "growth": "16%"},
]

quarterly_chart_data = [
    {"quarter": "Q1", "units_sold": 120, "growth": 8},
    {"quarter": "Q2", "units_sold": 135, "growth": 10},
    {"quarter": "Q3", "units_sold": 140, "growth": 12},
    {"quarter": "Q4", "units_sold": 155, "growth": 16},
]

regional_data = [
    {"region": "North", "revenue": "$1,800,000", "units_sold": 180, "growth": "15%"},
    {"region": "South", "revenue": "$1,500,000", "units_sold": 150, "growth": "10%"},
    {"region": "East", "revenue": "$1,200,000", "units_sold": 120, "growth": "8%"},
    {"region": "West", "revenue": "$1,000,000", "units_sold": 100, "growth": "5%"},
]

regional_pie_data = [
    {"region": "North", "units": 180},
    {"region": "South", "units": 150},
    {"region": "East", "units": 120},
    {"region": "West", "units": 100},
]

top_personnel = [
    {"employee": "Rodric Marques", "region": "North", "total_sales": "$500,000", "rating": "98%"},
    {"employee": "Jane Smith", "region": "South", "total_sales": "$450,000", "rating": "95%"},
    {"employee": "Alex Johnson", "region": "East", "total_sales": "$400,000", "rating": "93%"},
]

# --- Build report ---

report = Report(
    title="Annual Sales Report 2030",
    subtitle="Synthetic demo data — sales performance analysis",
    theme="modern",
    blocks=[
        # Overall performance KPIs
        Heading("Overall Sales Performance"),
        KPIRow({
            "Total Revenue": "$5,500,000",
            "Sales Growth Rate": "12%",
            "Total Units Sold": "550,000",
            "Target Achievement": "95%",
        }),

        # Quarterly units and growth chart
        Chart.bar(
            quarterly_chart_data,
            x="quarter",
            y=["units_sold", "growth"],
            title="Units Sold and Growth by Quarter",
            alt_text="Bar chart showing units sold and growth percentage by quarter",
        ),

        # Quarterly breakdown table
        Heading("Quarterly Breakdown"),
        Table(quarterly_data),

        Break(),

        # Sales by region
        Heading("Sales by Region"),
        Table(regional_data),

        # Regional pie chart
        Chart.pie(
            regional_pie_data,
            x="region",
            y="units",
            title="Units Sold by Region",
            alt_text="Pie chart showing distribution of units sold across four regions",
        ),

        # Top performing personnel
        Heading("Top Performing Sales Personnel"),
        Table(top_personnel),

        # Contact info
        Heading("Contact"),
        Text(
            "Phone: +740-794-9639\n"
            "Email: sales@example.com\n"
            "Address: 4067 Heavens Way, Los Angeles, CA 90017"
        ),
    ],
)

for ext in ("pdf", "pptx"):
    result = report.save(f"annual_sales_report.{ext}")
    print(result.path)
    for w in result.warnings:
        print(f"  {w.code}: {w.message}")

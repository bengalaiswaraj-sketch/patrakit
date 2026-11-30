"""Academic Performance Report — PDF and Word with synthetic data.

A student performance report covering benchmarking, trends, academic
awareness, learning style, and areas for improvement.

Run:
    python academic_performance.py
"""

from patrakit import Report, Heading, Text, KPIRow, Table, Chart, Break

# --- Synthetic student data ---

grade_average = 90
benchmark = 70
previous_grade_average = 70

subject_performance = [
    {"subject": "English", "grade_average": 80, "benchmark": 70},
    {"subject": "Maths", "grade_average": 90, "benchmark": 70},
    {"subject": "French", "grade_average": 90, "benchmark": 70},
    {"subject": "Science", "grade_average": 95, "benchmark": 75},
    {"subject": "History", "grade_average": 85, "benchmark": 72},
]

improvement_subjects = [
    {"subject": "English", "grade_average": 80, "benchmark": 70},
    {"subject": "Maths", "grade_average": 90, "benchmark": 70},
    {"subject": "French", "grade_average": 90, "benchmark": 70},
]

# --- Build report ---

report = Report(
    title="Academic Performance",
    subtitle="Synthetic demo data — student performance analysis",
    theme="modern",
    blocks=[
        # 1.1 Academic benchmarking
        Heading("1.1. Academic benchmarking"),
        KPIRow({
            "Grade average": str(grade_average),
            "Benchmark": str(benchmark),
        }),
        Text(
            "Above benchmark\n\n"
            "Your current average grade is above your ability benchmark, "
            "indicating that you are reaching your potential. "
            "For further reading, see Reference 1."
        ),

        # 1.2 Academic trends
        Heading("1.2. Academic trends"),
        KPIRow({
            "Grade average": str(grade_average),
            "Previous exam grade average": str(previous_grade_average),
        }),
        Text(
            "Trending up\n\n"
            "Your average grade is higher than your previous grade. "
            "For further reading, see Reference 2."
        ),

        # 1.3 Academic awareness
        Heading("1.3. Academic awareness"),
        Text(
            "Compared to your actual grades, your guessed grade is higher, "
            "which suggests academic overconfidence. "
            "For further reading, see Reference 3."
        ),

        # 1.4 Academic style
        Heading("1.4. Academic style"),
        Text(
            "You tend to be very good at a few subjects compared to your "
            "peers. For further reading, see Reference 4."
        ),

        Break(),

        # 1.5 Areas for improvement
        Heading("1.5. Areas for improvement"),
        Chart.bar(
            improvement_subjects,
            x="subject",
            y=["grade_average", "benchmark"],
            title="Grade average vs Benchmark",
            alt_text="Bar chart comparing grade average and benchmark for English, Maths, and French",
        ),
        Text(
            "Based on your ability benchmark, subjects where you have "
            "greatest potential for improvement are:\n\n"
            "- English\n"
            "- Maths\n"
            "- French\n\n"
            "For further reading, see Reference 5."
        ),

        # Full subject breakdown
        Heading("Subject performance breakdown"),
        Table(
            subject_performance,
            formats={
                "grade_average": "integer",
                "benchmark": "integer",
            },
        ),
    ],
)

for ext in ("pdf", "docx"):
    result = report.save(f"academic_performance.{ext}")
    print(result.path)
    for w in result.warnings:
        print(f"  {w.code}: {w.message}")

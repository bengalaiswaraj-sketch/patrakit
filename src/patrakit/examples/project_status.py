"""Weekly project status report — Word and PDF with synthetic data.

Run:
    python project_status.py
"""

from patrakit import Report, Heading, Text, BulletList, KPIRow, Table

milestones = [
    {"milestone": "Design review", "status": "Complete", "owner": "Design lead"},
    {"milestone": "Backend API", "status": "In progress", "owner": "Backend team"},
    {"milestone": "Frontend build", "status": "In progress", "owner": "Frontend team"},
    {"milestone": "Integration testing", "status": "Not started", "owner": "QA lead"},
    {"milestone": "Launch", "status": "Not started", "owner": "Project manager"},
]

report = Report(
    title="Project Status — Week 48",
    subtitle="Synthetic demo data",
    theme="modern",
    blocks=[
        Heading("Overall status"),
        Text(
            "The project is on track for the Q1 launch date. "
            "Backend API is 70% complete. Frontend work started this week."
        ),
        KPIRow({
            "Overall": "On track",
            "Sprint velocity": "34 pts",
            "Blockers": "1",
        }),
        Heading("Milestones"),
        Table(milestones),
        Heading("Work completed this week"),
        BulletList([
            "Finished user authentication endpoints",
            "Completed database schema migration",
            "Set up CI/CD pipeline for staging",
            "Reviewed and approved UI component library",
        ]),
        Heading("Risks and blockers"),
        BulletList([
            "Third-party payment API documentation is incomplete — awaiting vendor response",
            "One team member on leave next week — may slow frontend progress",
        ]),
        Heading("Plan for next week"),
        BulletList([
            "Complete remaining API endpoints for order management",
            "Start frontend integration with backend APIs",
            "Begin writing integration test cases",
        ]),
    ],
)

for ext in ("docx", "pdf"):
    result = report.save(f"project_status.{ext}")
    print(result.path)
    for w in result.warnings:
        print(f"  {w.code}: {w.message}")

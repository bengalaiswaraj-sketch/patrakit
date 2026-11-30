"""Weekly Project Status Report — PDF and Word with synthetic data.

A project management status report with deliverables, budget tracking,
timeline milestones, identified issues, and upcoming tasks.

Run:
    python project_status_report.py
"""

from patrakit import Report, Heading, Text, KPIRow, Table, BulletList, Break

# --- Synthetic project data ---

deliverables = [
    {"deliverable": "User research summary", "status": "Completed"},
    {"deliverable": "New UI wireframes for Home & Dashboard", "status": "Completed"},
    {"deliverable": "Prototype development", "status": "In Progress — 65%"},
    {"deliverable": "Backend API adjustments", "status": "In Progress — 40%"},
]

budget = [
    {"item": "Total Budget", "amount": "$25,000"},
    {"item": "Spent to Date", "amount": "$10,450"},
    {"item": "Remaining Balance", "amount": "$14,550"},
]

milestones = [
    {"milestone": "UX Research", "phase": "Week 1-2", "status": "Completed"},
    {"milestone": "Initial Wireframes", "phase": "Week 1-2", "status": "Completed"},
    {"milestone": "Interactive Prototype", "phase": "Week 3-4", "status": "In Progress"},
    {"milestone": "Usability Test Round 1", "phase": "Week 4-5", "status": "Not started"},
    {"milestone": "Final Revisions", "phase": "Week 4-5", "status": "Not started"},
]

issues = [
    {
        "issue": "API Response Delay",
        "priority": "High",
        "status": "In Progress",
        "summary": "Slow API causing loading delay",
    },
    {
        "issue": "Missing Onboarding Assets",
        "priority": "Medium",
        "status": "Pending",
        "summary": "Final assets not delivered",
    },
]

# --- Build report ---

report = Report(
    title="Weekly Project Status Report",
    subtitle="Synthetic demo data — project management template",
    theme="modern",
    blocks=[
        # Header info
        Heading("Project overview"),
        KPIRow({
            "Project Name": "Mobile App Redesign",
            "Manager": "Alex Johnson",
            "Completion": "45%",
        }),

        # Project Deliverables
        Heading("Project deliverables"),
        Table(deliverables),

        # Budget Updates
        Heading("Budget updates"),
        Table(budget),

        # Timeline
        Heading("Timeline"),
        Table(milestones),

        Break(),

        # Issues Identified
        Heading("Issues identified"),
        Table(issues),

        # Upcoming Tasks
        Heading("Upcoming tasks"),
        BulletList([
            "Complete prototype interactions",
            "Finalize onboarding screens once assets arrive",
            "Update stakeholder deck for Week 5 meeting",
        ]),
    ],
)

for ext in ("pdf", "docx"):
    result = report.save(f"project_status_report.{ext}")
    print(result.path)
    for w in result.warnings:
        print(f"  {w.code}: {w.message}")

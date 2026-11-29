# Automate a weekly project status report in Word with Python

## The problem

Every week you write the same kind of status report: overall progress,
milestones, what was done, risks, and next steps. Doing it manually in Word
is slow and the formatting drifts.

patrakit generates a formatted Word document from your data, so you can focus
on the content.

## Install

```bash
pip install patrakit
```

## Complete example

```python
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
        Text("The project is on track for the Q1 launch date."),
        KPIRow({"Overall": "On track", "Sprint velocity": "34 pts", "Blockers": "1"}),
        Heading("Milestones"),
        Table(milestones),
        Heading("Work completed this week"),
        BulletList([
            "Finished user authentication endpoints",
            "Completed database schema migration",
            "Set up CI/CD pipeline for staging",
        ]),
        Heading("Risks and blockers"),
        BulletList([
            "Third-party payment API documentation is incomplete",
            "One team member on leave next week",
        ]),
        Heading("Plan for next week"),
        BulletList([
            "Complete remaining API endpoints",
            "Start frontend integration",
        ]),
    ],
)

for ext in ("docx", "pdf"):
    result = report.save(f"project_status.{ext}")
    print(result.path)
```

## Use your own data

Pull milestone data from your project tracker (Jira, Linear, GitHub Projects)
and format it as a list of dictionaries.

## Common errors

- **Empty bullet list**: `BulletList` needs at least one item.
- **Table columns mismatch**: If you specify `columns`, make sure the keys match your data.

## Limits

- Word documents use built-in styles. Complex custom layouts need a template (Pro feature).
- Charts in Word are embedded as images — they are not editable in Word.

## Links

- [Full example source](https://github.com/bengalaiswaraj-sketch/patrakit/blob/main/src/patrakit/examples/project_status.py)
- [patrakit documentation](https://github.com/bengalaiswaraj-sketch/patrakit)

---

patrakit Pro (planned, not on sale) will add premium designs and Word templates.
[Learn more](https://github.com/bengalaiswaraj-sketch/patrakit/blob/main/docs/pro.md).

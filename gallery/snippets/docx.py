"""Gallery snippet for Word output."""

from patrakit import Report, Heading, BulletList

Report(
    title="Weekly Status",
    blocks=[
        Heading("Done this week"),
        BulletList([
            "Login flow shipped",
            "12 bugs closed",
        ]),
    ],
).save("status.docx")

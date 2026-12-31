from __future__ import annotations

from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def build_pdf_report(
    title: str,
    dataset_name: str,
    kpis: dict[str, str],
    quality_notes: list[str],
    methodology: str,
    caveats: list[str],
) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, title=title)
    styles = getSampleStyleSheet()
    story = [
        Paragraph(title, styles["Title"]),
        Spacer(1, 8),
        Paragraph(f"Dataset: {dataset_name}", styles["Normal"]),
        Spacer(1, 14),
        Paragraph("Key Metrics", styles["Heading2"]),
    ]

    kpi_rows = [["Metric", "Value"]] + [[k, v] for k, v in kpis.items()]
    table = Table(kpi_rows, colWidths=[240, 220])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F766E")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.extend([table, Spacer(1, 14), Paragraph("Data Quality Observations", styles["Heading2"])])

    for note in quality_notes or ["No cleaning anomalies logged."]:
        story.append(Paragraph(f"- {note}", styles["Normal"]))

    story.extend(
        [
            Spacer(1, 14),
            Paragraph("Methodology", styles["Heading2"]),
            Paragraph(methodology, styles["Normal"]),
            Spacer(1, 14),
            Paragraph("Caveats & Attribution", styles["Heading2"]),
        ]
    )
    for caveat in caveats or ["Verify source records before external decisions."]:
        story.append(Paragraph(f"- {caveat}", styles["Normal"]))

    doc.build(story)
    return buffer.getvalue()
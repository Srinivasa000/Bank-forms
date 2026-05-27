from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.models.schemas import FormDocument


class PdfExportService:
    def build_completed_packet(self, document: FormDocument, answers: dict[str, str]) -> bytes:
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
        styles = getSampleStyleSheet()
        story = [
            Paragraph("Completed Bank Form Packet", styles["Title"]),
            Paragraph(f"Source file: {document.file_name}", styles["Normal"]),
            Paragraph(f"Document ID: {document.id}", styles["Normal"]),
            Spacer(1, 16),
        ]

        rows = [["Field", "Answer"]]
        for field in document.fields:
            rows.append([field.label, answers.get(field.id, "")])

        table = Table(rows, colWidths=[220, 280])
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8F1FF")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#102033")),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CCD6E0")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                ]
            )
        )
        story.append(table)
        story.append(Spacer(1, 16))
        story.append(Paragraph("Review all details before submitting to the bank.", styles["Italic"]))
        doc.build(story)
        return buffer.getvalue()


from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.platypus import Table

def generate_pdf(path, summary, suspicious):
    doc = SimpleDocTemplate(path)
    elements = []
    styles = getSampleStyleSheet()

    elements.append(Paragraph("Echo-Audit Report", styles['Heading1']))
    elements.append(Spacer(1, 12))
    elements.append(Paragraph(f"Trust Score: {summary}", styles['Normal']))
    elements.append(Spacer(1, 12))

    data = [["Transaction ID", "Amount", "Risk"]]
    for tx in suspicious:
        data.append([tx.transaction.transaction_id, tx.transaction.amount, tx.risk_level])

    table = Table(data)
    elements.append(table)

    doc.build(elements)

"""Printable event summary, grouped by lot and by bidder."""
from collections import Counter
from xml.sax.saxutils import escape

from django.http import HttpResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import LongTable, Paragraph, SimpleDocTemplate, Spacer

from .exports import safe_filename


pdfmetrics.registerFont(TTFont("Vera", "Vera.ttf"))
pdfmetrics.registerFont(TTFont("VeraBold", "VeraBd.ttf"))
NAVY = colors.HexColor("#14293f")
BODY = ParagraphStyle("body", fontName="Vera", fontSize=9, leading=12, textColor=NAVY)
NUMBER = ParagraphStyle("number", parent=BODY, alignment=2)
HEADING = ParagraphStyle("heading", parent=BODY, fontName="VeraBold", fontSize=13,
                         leading=17, spaceBefore=15, spaceAfter=6, keepWithNext=True)


def money(amount):
    return f"${amount:,.2f}"


def table(headers, widths, rows, numeric):
    data = [headers]
    for row in rows:
        data.append([
            Paragraph(escape(str(value)), NUMBER if i in numeric else BODY)
            for i, value in enumerate(row)
        ])
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONT", (0, 0), (-1, 0), "VeraBold", 9),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    for i in numeric:
        style.append(("ALIGN", (i, 0), (i, 0), "RIGHT"))
    return LongTable(data, colWidths=widths, repeatRows=1, style=style)


def export_pdf(event):
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'inline; filename="{safe_filename(event)}_report.pdf"'
    doc = SimpleDocTemplate(response, pagesize=letter, title=f"{event.title} - Sale report",
                            leftMargin=36, rightMargin=36, topMargin=48, bottomMargin=48)
    sales = list(event.sales.select_related("bidder"))
    bidders = list(event.bidders.all())
    counts = Counter()
    totals = Counter()
    lot_rows = []
    for sale in sales:
        counts[sale.bidder_id] += 1
        totals[sale.bidder_id] += sale.line_total
        lot_rows.append((sale.lot or "-", sale.description, sale.bidder or "Unassigned",
                         sale.quantity, money(sale.amount), money(sale.line_total)))
    recorded = {sale.lot for sale in sales}
    available = [lot for lot in event.catalog_lots.all() if lot.number not in recorded]
    bidder_rows = [
        (f"#{b.number}", b.name or "Name not recorded", counts[b.pk], money(totals[b.pk]))
        for b in bidders
    ]
    subtitle = event.sale_date.strftime("%B %d, %Y")
    if event.location:
        subtitle += "  |  " + event.location
    story = [
        Paragraph(escape(event.title), ParagraphStyle("title", parent=HEADING,
                                                     fontSize=19, leading=24)),
        Paragraph(escape(subtitle), BODY),
        Spacer(1, 14),
        table(["Total sales", "Lots sold", "Bidders", "Unassigned lots", "Unassigned amount"],
              [123, 74, 68, 110, 153],
              [(money(sum(totals.values())), len(sales), len(bidders), counts[None],
                money(totals[None]))], {0, 1, 2, 3, 4}),
        Paragraph("Lots sold", HEADING),
        table(["Lot", "Description", "Buyer", "Qty", "Unit price", "Total"],
              [43, 151, 130, 36, 80, 88], lot_rows, {3, 4, 5})
        if sales else Paragraph("No sales recorded.", BODY),
        Paragraph("Bidder totals", HEADING),
        table(["Bidder", "Name", "Lots bought", "Total"], [76, 225, 88, 139],
              bidder_rows, {2, 3}) if bidders else Paragraph("No bidders registered.", BODY),
    ]
    if available:
        story.extend([
            Paragraph("Unsold pre-loaded lots", HEADING),
            table(["Lot", "Description", "Qty"], [76, 376, 76],
                  [(lot.number, lot.description, lot.quantity) for lot in available], {2}),
        ])

    def page_labels(canvas, document):
        canvas.setFillColor(NAVY)
        canvas.setFont("VeraBold", 9)
        canvas.drawString(42, 760, "AUCTION CLERK   /   SALE REPORT")
        canvas.setFont("Vera", 9)
        canvas.drawRightString(570, 760, event.sale_date.isoformat())
        canvas.drawRightString(570, 26, f"Page {document.page}")

    doc.build(story, onFirstPage=page_labels, onLaterPages=page_labels)
    return response

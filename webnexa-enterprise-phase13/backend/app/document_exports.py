from __future__ import annotations

import csv
from io import BytesIO, StringIO
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


def _register_unicode_font() -> str:
    regular = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    bold = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    if regular.exists() and bold.exists():
        if "WebnexaDejaVu" not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont("WebnexaDejaVu", str(regular)))
            pdfmetrics.registerFont(TTFont("WebnexaDejaVu-Bold", str(bold)))
        return "WebnexaDejaVu"
    return "Helvetica"


def _pdf(title: str, subtitle: str, rows: list[tuple[str, str]], note: str = "") -> bytes:
    output = BytesIO()
    font = _register_unicode_font()
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="WNTitle", parent=styles["Title"], fontName=font,
                              fontSize=19, leading=24, textColor=colors.HexColor("#15243a"),
                              alignment=TA_LEFT, spaceAfter=5*mm))
    styles.add(ParagraphStyle(name="WNBody", parent=styles["BodyText"], fontName=font,
                              fontSize=9, leading=14, spaceAfter=2*mm))
    styles.add(ParagraphStyle(name="WNLabel", parent=styles["BodyText"], fontName=font,
                              fontSize=8, leading=11, textColor=colors.HexColor("#526174")))
    styles.add(ParagraphStyle(name="WNNote", parent=styles["BodyText"], fontName=font,
                              fontSize=8, leading=12, textColor=colors.HexColor("#596579")))
    story = [
        Paragraph("WEBNEXA", ParagraphStyle("Brand", parent=styles["Heading2"], fontName=font,
                                           textColor=colors.HexColor("#2457a7"), fontSize=12)),
        Paragraph(escape(title), styles["WNTitle"]),
        Paragraph(escape(subtitle), styles["WNBody"]),
        Spacer(1, 4*mm),
    ]
    table_data = []
    for label, value in rows:
        table_data.append([Paragraph(escape(label), styles["WNLabel"]),
                           Paragraph(escape(str(value) or "—").replace("\n", "<br/>"), styles["WNBody"])])
    table = Table(table_data, colWidths=[48*mm, 115*mm], hAlign="LEFT")
    table.setStyle(TableStyle([
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("BACKGROUND", (0,0), (0,-1), colors.HexColor("#f1f4f8")),
        ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#d9e0e8")),
        ("LEFTPADDING", (0,0), (-1,-1), 8),
        ("RIGHTPADDING", (0,0), (-1,-1), 8),
        ("TOPPADDING", (0,0), (-1,-1), 7),
        ("BOTTOMPADDING", (0,0), (-1,-1), 7),
    ]))
    story.extend([table, Spacer(1, 7*mm)])
    if note:
        story.append(Paragraph(escape(note), styles["WNNote"]))
    story.append(Spacer(1, 12*mm))
    story.append(Paragraph("WEBNEXA · Hujjat avtomatik shakllantirildi. Imzolashdan oldin ma’lumotlarni tekshiring.",
                           styles["WNNote"]))
    SimpleDocTemplate(output, pagesize=A4, rightMargin=22*mm, leftMargin=22*mm,
                      topMargin=18*mm, bottomMargin=18*mm, title=title,
                      author="WEBNEXA").build(story)
    return output.getvalue()


def quote_pdf(quote, client) -> bytes:
    rows = [
        ("Taklif raqami", quote.quote_number),
        ("Mijoz tashkiloti", client.company_name),
        ("Aloqa shaxsi", client.contact_name),
        ("Elektron pochta", client.email),
        ("Telefon", client.phone),
        ("Xizmat / loyiha", quote.title),
        ("Taklif qiymati", f"{quote.amount:,.0f} {quote.currency}"),
        ("Holati", quote.status),
        ("Amal qilish muddati", quote.valid_until or "Ko‘rsatilmagan"),
        ("Izohlar", quote.notes or "—"),
    ]
    return _pdf("TIJORAT TAKLIFI", f"Taklif: {quote.quote_number}", rows,
                "Ushbu hujjat tijorat taklifi loyihasidir. Narx, ish hajmi, muddat va shartlar tomonlar kelishuvi bilan tasdiqlanadi.")


def contract_pdf(contract, client, project=None) -> bytes:
    rows = [
        ("Shartnoma raqami", contract.contract_number),
        ("Buyurtmachi", client.company_name),
        ("Vakil", client.contact_name),
        ("E-pochta / telefon", " / ".join(x for x in (client.email, client.phone) if x) or "—"),
        ("Loyiha", project.name if project else "Ko‘rsatilmagan"),
        ("Shartnoma predmeti", contract.title),
        ("Shartnoma qiymati", f"{contract.amount:,.0f} {contract.currency}"),
        ("Holati", contract.status),
        ("Imzolangan sana", contract.signed_date or "Hali imzolanmagan"),
    ]
    note = ("LOYIHA / NAMUNA. Bu avtomatik shakllantirilgan ma’lumotnoma to‘liq yuridik shartnoma o‘rnini bosmaydi. "
            "Tomonlarning rekvizitlari, ish hajmi, topshirish-qabul qilish, javobgarlik, nizolarni hal qilish, "
            "maxfiylik va shaxsiy ma’lumotlar shartlari mutaxassis tomonidan to‘ldirilib tekshirilishi kerak.")
    return _pdf("SHARTNOMA MA’LUMOTNOMASI", f"Shartnoma: {contract.contract_number}", rows, note)


def finance_csv(invoices, payments, expenses, clients) -> bytes:
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["record_type", "document_number", "date", "client", "currency",
                     "amount", "status_or_category", "related_id"])
    client_names = {x.id: x.company_name for x in clients}
    invoice_numbers = {x.id: x.invoice_number for x in invoices}
    for x in invoices:
        writer.writerow(["invoice", x.invoice_number, x.issued_date, client_names.get(x.client_id, ""),
                         x.currency, x.amount, x.status, x.project_id or ""])
    for x in payments:
        writer.writerow(["payment", invoice_numbers.get(x.invoice_id, f"invoice-{x.invoice_id}"),
                         x.paid_date, "", x.currency, x.amount, x.method, x.invoice_id])
    for x in expenses:
        writer.writerow(["expense", "", x.expense_date, "", x.currency, x.amount, x.category,
                         x.project_id or ""])
    return ("\ufeff" + output.getvalue()).encode("utf-8")
